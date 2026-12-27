//! Reads typo's Rust source and writes a Blood tree of types, signatures and shared-state handles.
//! usage: stubgen <typo checkout> <out dir>
use quote::ToTokens;
use std::collections::{BTreeMap, BTreeSet, HashMap, HashSet};
use std::fmt::Write as _;
use std::path::Path;
use syn::*;

const KEYWORDS: &[&str] = &[
    "all", "race", "race_ok", "scope", "fork", "view", "provide", "service", "layer", "bundle", "move", "mut", "test",
    "region", "recur", "defer", "errdefer", "from", "needs", "fails", "fail", "type", "loop", "is", "namespace", "linear",
    "priv", "pub", "fn", "struct", "enum", "trait", "impl", "match", "if", "else", "for", "in", "while", "return", "break",
    "continue", "let", "const", "true", "false", "try", "catch", "assert", "extern", "where", "requires", "ensures",
    "self", "Self", "dyn", "as", "use", "copy", "with_timeout", "async", "await", "yield", "static", "unsafe", "macro",
];
fn id(s: &str) -> String {
    let s = s.strip_prefix("r#").unwrap_or(s);
    if KEYWORDS.contains(&s) { format!("r#{s}") } else { s.to_owned() }
}

#[derive(Default)]
struct Module {
    ns: String,
    rel: String,
    types: HashSet<String>,
    uses: HashMap<String, Vec<String>>,
    globs: Vec<Vec<String>>,
    items: Vec<Item>,
}

struct Gen {
    mods: BTreeMap<String, Module>,
    aliases: HashMap<String, (String, ItemType)>,
    generic_arity: HashMap<String, usize>,
    impure: HashSet<String>,
    cells: BTreeMap<String, String>,
    chans: BTreeMap<String, String>,
    notes: Vec<String>,
}

fn is_test(attrs: &[Attribute]) -> bool {
    attrs.iter().any(|a| {
        let t = a.to_token_stream().to_string().replace(' ', "");
        (t.contains("cfg(") && t.contains("test") && !t.contains("not(test)")) || t == "#[test]"
            || t == "#[cfg(windows)]" || t.contains("target_os=\"windows\"") && !t.contains("not(")
            || t == "#[cfg(not(any(unix,windows)))]" || t == "#[cfg(not(unix))]"
    })
}

fn collect_use(tree: &UseTree, prefix: Vec<String>, m: &mut Module) {
    match tree {
        UseTree::Path(p) => { let mut v = prefix; v.push(p.ident.to_string()); collect_use(&p.tree, v, m) }
        UseTree::Name(n) => {
            let mut v = prefix;
            if n.ident == "self" { if let Some(l) = v.last().cloned() { m.uses.insert(l, v); } return }
            v.push(n.ident.to_string()); m.uses.insert(n.ident.to_string(), v);
        }
        UseTree::Rename(r) => { let mut v = prefix; if r.ident != "self" { v.push(r.ident.to_string()); } m.uses.insert(r.rename.to_string(), v); }
        UseTree::Glob(_) => m.globs.push(prefix),
        UseTree::Group(g) => for t in &g.items { collect_use(t, prefix.clone(), m) },
    }
}

fn load_items(items: Vec<Item>, ns: &str, rel: &str, mods: &mut BTreeMap<String, Module>) {
    let mut m = Module { ns: ns.into(), rel: rel.into(), ..Default::default() };
    for item in items {
        match &item {
            Item::Use(u) if !is_test(&u.attrs) => collect_use(&u.tree, vec![], &mut m),
            Item::Mod(x) => {
                if !is_test(&x.attrs) { if let Some((_, inner)) = &x.content { load_items(inner.clone(), &format!("{ns}.{}", x.ident), rel, mods) } }
                continue;
            }
            Item::Struct(s) if !is_test(&s.attrs) => { m.types.insert(s.ident.to_string()); }
            Item::Enum(s) if !is_test(&s.attrs) => { m.types.insert(s.ident.to_string()); }
            Item::Type(s) if !is_test(&s.attrs) => { m.types.insert(s.ident.to_string()); }
            Item::Trait(s) if !is_test(&s.attrs) => { m.types.insert(s.ident.to_string()); }
            Item::Fn(f) if is_test(&f.attrs) => continue,
            Item::Impl(f) if is_test(&f.attrs) => continue,
            Item::Struct(_) | Item::Enum(_) | Item::Type(_) | Item::Trait(_) | Item::Use(_) => continue,
            _ => {}
        }
        m.items.push(item);
    }
    mods.insert(ns.into(), m);
}

fn walk(dir: &Path, root: &Path, mods: &mut BTreeMap<String, Module>) {
    let mut es: Vec<_> = std::fs::read_dir(dir).unwrap().map(|e| e.unwrap().path()).collect();
    es.sort();
    for p in es {
        if p.is_dir() { walk(&p, root, mods); continue }
        if p.extension().is_none_or(|e| e != "rs") { continue }
        let rel = p.strip_prefix(root).unwrap().to_string_lossy().into_owned();
        let stem = rel.trim_end_matches(".rs").trim_end_matches("/mod").to_owned();
        if stem == "main" || stem.ends_with("_cases") || stem.contains("tests") || stem.contains("windows") || stem.ends_with("upstream_test_adapter") { continue }
        let ns = if stem == "lib" { "typo".into() } else { format!("typo.{}", stem.replace('/', ".")) };
        let file = parse_file(&std::fs::read_to_string(&p).unwrap()).unwrap_or_else(|e| panic!("{rel}: {e}"));
        load_items(file.items, &ns, &rel, mods);
    }
}

impl Gen {
    /// Absolute `ns.Type` for a path used inside module `ns`, or None when it is external.
    fn resolve(&self, segs: &[String], ns: &str, depth: usize) -> Option<String> {
        if depth > 12 { return None }
        let (mut cur, mut i) = (ns.to_owned(), 0);
        let mut anchored = false;
        while i < segs.len() {
            match segs[i].as_str() {
                "crate" | "typo" => { cur = "typo".into(); anchored = true }
                "self" => anchored = true,
                "super" => { cur = cur.rsplit_once('.').map(|x| x.0.to_owned())?; anchored = true }
                _ => break,
            }
            i += 1;
        }
        let rest = &segs[i..];
        if rest.is_empty() { return None }
        // walk child modules
        let mut j = 0;
        let mut at = cur.clone();
        while j + 1 < rest.len() {
            let next = format!("{at}.{}", rest[j]);
            if self.mods.contains_key(&next) { at = next; j += 1 } else { break }
        }
        let name = &rest[j];
        if let Some(m) = self.mods.get(&at) {
            if j + 1 == rest.len() && m.types.contains(name) { return Some(format!("{at}.{name}")) }
            if let Some(full) = m.uses.get(name) {
                let mut v = full.clone(); v.extend(rest[j + 1..].iter().cloned());
                if v != segs { return self.resolve(&v, &at, depth + 1) }
            }
            if j + 1 == rest.len() {
                for g in &m.globs { let mut v = g.clone(); v.push(name.clone()); if let Some(r) = self.resolve(&v, &at, depth + 1) { return Some(r) } }
            }
        }
        if !anchored { return None }
        None
    }

    fn short(s: &str) -> String {
        let mut out = String::new(); let mut up = true;
        for c in s.trim_start_matches("typo.").chars() { if c.is_ascii_alphanumeric() { if up { out.extend(c.to_uppercase()); up = false } else { out.push(c) } } else { up = true } }
        out
    }
    fn cell(&mut self, inner: String) -> String {
        let n = format!("Cell{}", Self::short(&inner)); self.cells.insert(inner, n.clone()); format!("typo.world.{n}")
    }
    fn chan(&mut self, inner: String) -> String {
        let n = format!("Chan{}", Self::short(&inner)); self.chans.insert(inner, n.clone()); format!("typo.world.{n}")
    }

    fn args(&mut self, a: &PathArguments, c: &Ctx) -> Vec<String> {
        match a { PathArguments::AngleBracketed(b) => b.args.iter().filter_map(|x| if let GenericArgument::Type(t) = x { Some(self.ty(t, c)) } else { None }).collect(), _ => vec![] }
    }
    fn callable(&mut self, bounds: &[&TypeParamBound], c: &Ctx) -> Option<String> {
        for b in bounds { if let TypeParamBound::Trait(t) = b {
            let s = t.path.segments.last().unwrap(); let n = s.ident.to_string();
            if n.starts_with("Fn") { if let PathArguments::Parenthesized(p) = &s.arguments {
                let ps: Vec<_> = p.inputs.iter().map(|t| match t { Type::Reference(r) if r.mutability.is_some() => format!("mut {}", self.ty(&r.elem, c)), Type::Reference(_) => self.ty(t, c), t if prim(t) => self.ty(t, c), t => format!("move {}", self.ty(t, c)) }).collect();
                let (r, f) = match &p.output { ReturnType::Default => ("()".into(), String::new()), ReturnType::Type(_, t) => self.ret(t, c) };
                return Some(format!("({}) -> {r}{f}", ps.join(", ")))
            } }
        } }
        None
    }
    /// return type + fails clause
    fn ret(&mut self, t: &Type, c: &Ctx) -> (String, String) {
        if let Type::Path(p) = t { let s = p.path.segments.last().unwrap(); if s.ident == "Result" {
            let a = self.args(&s.arguments, c);
            let ok = a.first().cloned().unwrap_or("()".into());
            let e = a.get(1).cloned().unwrap_or("typo.Error".into());
            let e = if e == "str" { "typo.Error".into() } else { e };
            if e == "()" { return (format!("Option<{ok}>"), String::new()) }
            if e.contains('<') || e.contains('(') { return (format!("Result<{ok}, {e}>"), String::new()) }
            return (ok, format!(" fails {{ {e} }}"))
        } }
        (self.ty(t, c), String::new())
    }

    fn ty(&mut self, t: &Type, c: &Ctx) -> String {
        match t {
            Type::Reference(r) => self.ty(&r.elem, c),
            Type::Paren(p) => self.ty(&p.elem, c),
            Type::Group(p) => self.ty(&p.elem, c),
            Type::Slice(s) => format!("Vec<{}>", self.ty(&s.elem, c)),
            Type::Array(a) => { let e = self.ty(&a.elem, c); let l = a.len.to_token_stream().to_string(); if l.chars().all(|c| c.is_ascii_digit()) { format!("[{e}; {l}]") } else { format!("Vec<{e}>") } }
            Type::Tuple(x) if x.elems.is_empty() => "()".into(),
            Type::Tuple(x) => { let v: Vec<_> = x.elems.iter().map(|t| self.ty(t, c)).collect(); if v.len() == 1 { v[0].clone() } else { format!("({})", v.join(", ")) } }
            Type::Never(_) => "()".into(),
            Type::BareFn(f) => { let ps: Vec<_> = f.inputs.iter().map(|a| self.ty(&a.ty, c)).collect(); let r = match &f.output { ReturnType::Default => "()".into(), ReturnType::Type(_, t) => self.ty(t, c) }; format!("fn({}) -> {r}", ps.join(", ")) }
            Type::ImplTrait(i) => self.bounds(&i.bounds.iter().collect::<Vec<_>>(), c),
            Type::TraitObject(i) => self.bounds(&i.bounds.iter().collect::<Vec<_>>(), c),
            Type::Infer(_) => "u64".into(),
            Type::Path(p) => self.path(p, c),
            _ => { self.notes.push(format!("{}: type {}", c.ns, t.to_token_stream())); "typo.rt.Opaque".into() }
        }
    }
    fn bounds(&mut self, b: &[&TypeParamBound], c: &Ctx) -> String {
        for x in b { if let TypeParamBound::Trait(t) = x {
            let s = t.path.segments.last().unwrap(); let n = s.ident.to_string();
            if n.starts_with("Fn") { self.notes.push(format!("{}: stored callback {}", c.ns, t.to_token_stream())); return "typo.rt.Callback".into() }
            match n.as_str() {
                "Write" => return "typo.rt.Writer".into(),
                "Read" | "BufRead" | "ReadWrite" => return "typo.rt.Reader".into(),
                "AsRef" | "Into" | "Borrow" => { let a = self.args(&s.arguments, c); return a.first().cloned().unwrap_or("str".into()) }
                "ToString" | "Display" | "Debug" => return "str".into(),
                "Iterator" | "IntoIterator" | "DoubleEndedIterator" | "ExactSizeIterator" => {
                    if let PathArguments::AngleBracketed(a) = &s.arguments { for g in &a.args { if let GenericArgument::AssocType(x) = g { let e = self.ty(&x.ty, c); return format!("Vec<{e}>") } } }
                }
                "Error" => return "typo.Error".into(),
                _ => { let segs: Vec<_> = t.path.segments.iter().map(|s| s.ident.to_string()).collect(); if let Some(r) = self.resolve(&segs, &c.ns, 0) { return r } }
            }
        } }
        "typo.rt.Opaque".into()
    }
    fn path(&mut self, p: &TypePath, c: &Ctx) -> String {
        let segs: Vec<String> = p.path.segments.iter().map(|s| s.ident.to_string()).collect();
        let last = p.path.segments.last().unwrap();
        let n = last.ident.to_string();
        if n == "Self" { return c.self_ty.clone().unwrap_or("Self".into()) }
        if segs.len() == 1 { if let Some(b) = c.generics.get(&n) { return b.clone() } }
        if let Some(abs) = self.resolve(&segs, &c.ns, 0) {
            if let Some((ns, a)) = self.aliases.get(&abs).cloned() {
                let given = self.args(&last.arguments, c);
                let mut g = HashMap::new();
                for (i, p) in a.generics.type_params().enumerate() { g.insert(p.ident.to_string(), given.get(i).cloned().or_else(|| p.default.as_ref().map(|d| self.ty(d, c))).unwrap_or("typo.Error".into())); }
                return self.ty(&a.ty, &Ctx { ns, generics: g, self_ty: None });
            }
            let a = if self.generic_arity.get(&abs).copied().unwrap_or(0) > 0 { self.args(&last.arguments, c) } else { vec![] };
            let (ns, name) = abs.rsplit_once('.').unwrap();
            let abs = format!("{}.{name}", ns.split('.').map(id).collect::<Vec<_>>().join("."));
            return if a.is_empty() { abs } else { format!("{abs}<{}>", a.join(", ")) };
        }
        let mut full = segs.clone();
        if let Some(u) = self.mods.get(&c.ns).and_then(|m| m.uses.get(&segs[0])) { let mut v = u.clone(); v.extend(segs[1..].iter().cloned()); full = v }
        let fullname = full.join("::");
        let real = full.last().unwrap().clone();
        let a = self.args(&last.arguments, c);
        let a0 = a.first().cloned().unwrap_or("()".into());
        if fullname.starts_with("std::io::Error") || real == "FromUtf8Error" || real == "ParseIntError" { return "typo.Error".into() }
        match real.as_str() {
            "String" | "str" | "Path" | "PathBuf" | "OsStr" | "OsString" | "char" if real != "char" => "str".into(),
            "char" => "u32".into(),
            "usize" | "u64" | "u128" => "u64".into(),
            "isize" | "i64" | "i128" => "i64".into(),
            "u8" | "u16" | "u32" | "i8" | "i16" | "i32" | "f32" | "f64" | "bool" => real,
            "Vec" => format!("Vec<{a0}>"),
            "Option" => format!("Option<{a0}>"),
            "Result" => { let e = a.get(1).cloned().unwrap_or("typo.Error".into()); let e = if e == "str" { "typo.Error".into() } else { e }; format!("Result<{a0}, {e}>") }
            "Cow" | "Arc" | "Rc" | "Box" | "Weak" | "MutexGuard" | "RwLockReadGuard" | "RwLockWriteGuard" | "Ref" | "RefMut" | "Pin" | "Lazy" => {
                if real == "Box" { if let PathArguments::AngleBracketed(b) = &last.arguments { if let Some(GenericArgument::Type(Type::Path(tp))) = b.args.first() { let s: Vec<_> = tp.path.segments.iter().map(|s| s.ident.to_string()).collect(); if self.resolve(&s, &c.ns, 0).is_some() || s == ["Self"] { return format!("Box<{a0}>") } } } }
                a0
            }
            "Mutex" | "RwLock" | "RefCell" | "Cell" | "OnceLock" | "OnceCell" | "LazyLock" if a0 != "typo.rt.Opaque" => {
                let inner = if real.starts_with("Once") { format!("Option<{a0}>") } else { a0 };
                if c.generics.values().any(|g| *g == inner) { self.notes.push(format!("{}: generic cell {inner}", c.ns)); return "typo.rt.Opaque".into() }
                self.cell(inner)
            }
            "AtomicBool" => "typo.rt.Flag".into(),
            s if s.starts_with("Atomic") => "typo.rt.Counter".into(),
            "Condvar" => "typo.rt.Signal".into(),
            "Sender" | "SyncSender" | "Receiver" => self.chan(a0),
            "HashMap" => format!("Map<{a0}, {}>", a.get(1).cloned().unwrap_or("()".into())),
            "BTreeMap" => format!("std.BTreeMap<{a0}, {}>", a.get(1).cloned().unwrap_or("()".into())),
            "HashSet" => format!("Set<{a0}>"),
            "BTreeSet" => format!("std.BTreeSet<{a0}>"),
            "VecDeque" => format!("std.VecDeque<{a0}>"),
            "PhantomData" => "()".into(),
            "Duration" | "Instant" | "SystemTime" | "File" | "Command" | "Child" | "ExitStatus" | "Output" | "Stdio" => format!("typo.rt.{real}"),
            "ChildStdin" | "ChildStdout" | "ChildStderr" | "TcpListener" | "TcpStream" | "UnixListener" | "UnixStream" | "OwnedFd" | "BorrowedFd" | "PipeReader" => "typo.rt.File".into(),
            "ExitCode" => "u8".into(),
            "Metadata" => "std.sys.Stat".into(),
            "JoinHandle" | "ScopedJoinHandle" => "typo.rt.JoinHandle".into(),
            "BufReader" | "Stdin" | "StdinLock" | "Take" | "Lines" | "Split" => "typo.rt.Reader".into(),
            "BufWriter" | "Stdout" | "Stderr" | "StdoutLock" | "Cursor" => "typo.rt.Writer".into(),
            "JsonValue" | "Object" | "Value" => "typo.json.Value".into(),
            "Regex" => "typo.rx.Regex".into(),
            "Url" => "std.url.Url".into(),
            "RangeInclusive" | "Range" => format!("({a0}, {a0})"),
            "Ordering" => "Ordering".into(),
            "Reverse" => a0,
            _ => { self.notes.push(format!("{}: external type {fullname}", c.ns)); "typo.rt.Opaque".into() }
        }
    }

    fn sig(&mut self, f: &Signature, c: &Ctx, owner: Option<&str>, key: &str) -> String {
        let mut c = c.clone();
        let mut fns: HashMap<String, String> = HashMap::new();
        let mut gens = vec![];
        let mut preds: Vec<(String, Vec<&TypeParamBound>)> = f.generics.type_params().map(|p| (p.ident.to_string(), p.bounds.iter().collect())).collect();
        if let Some(w) = &f.generics.where_clause { for p in &w.predicates { if let WherePredicate::Type(t) = p { let n = t.bounded_ty.to_token_stream().to_string(); if let Some(x) = preds.iter_mut().find(|x| x.0 == n) { x.1.extend(t.bounds.iter()) } } } }
        for (n, b) in &preds {
            if let Some(s) = self.callable(b, &c) { fns.insert(n.clone(), s); }
            else { let m = self.bounds(b, &c); if m == "typo.rt.Opaque" { gens.push(n.clone()); c.generics.insert(n.clone(), n.clone()); } else { c.generics.insert(n.clone(), m); } }
        }
        let mut ps = vec![]; let mut cbs = vec![]; let mut self_first = false; let mut open_row = false;
        for a in &f.inputs { match a {
            FnArg::Receiver(r) => { self_first = true; let t = c.self_ty.clone().unwrap(); ps.push(if r.reference.is_none() { format!("move this: {t}") } else if r.mutability.is_some() { format!("mut this: {t}") } else { format!("this: {t}") }) }
            FnArg::Typed(p) => {
                let n = match &*p.pat { Pat::Ident(i) => id(i.ident.to_string().trim_start_matches('_')), _ => format!("arg{}", ps.len()) };
                let n = if n.is_empty() { format!("arg{}", ps.len()) } else { n };
                let (inner, by_mut, by_ref) = match &*p.ty { Type::Reference(r) => (&*r.elem, r.mutability.is_some(), true), t => (t, false, false) };
                let cb = match inner {
                    Type::ImplTrait(i) => self.callable(&i.bounds.iter().collect::<Vec<_>>(), &c),
                    Type::TraitObject(i) if by_ref => self.callable(&i.bounds.iter().collect::<Vec<_>>(), &c),
                    Type::Path(t) if t.path.get_ident().is_some() => fns.get(&t.path.get_ident().unwrap().to_string()).cloned(),
                    _ => None,
                };
                if let Some(s) = cb { let (h, tail) = match s.split_once(" fails ") { Some((h, _)) => { open_row = true; (h.to_owned(), " fails E".to_owned()) } None => (s, String::new()) }; ps.push(format!("{n}: {h} from {{ {n} }}{tail}")); cbs.push(n); continue }
                let t = self.ty(inner, &c);
                ps.push(if by_mut { format!("mut {n}: {t}") } else if by_ref || prim(inner) { format!("{n}: {t}") } else { format!("move {n}: {t}") });
            }
        } }
        let (r, fails) = match &f.output { ReturnType::Default => ("()".to_owned(), String::new()), ReturnType::Type(_, t) => {
            if let Type::Reference(rr) = &**t { let x = self.ty(&rr.elem, &c); if self_first && x != "str" && !x.starts_with("Vec<") { (format!("view {x}"), String::new()) } else { (x, String::new()) } } else { self.ret(t, &c) } } };
        let fails = if !open_row { fails } else if fails.is_empty() { " fails E".to_owned() } else { fails.replace(" }", ", E }") };
        let name = match owner { Some(o) => format!("{o}.{}", id(&f.ident.to_string())), None => id(&f.ident.to_string()) };
        let g = if gens.is_empty() { String::new() } else { format!("<{}>", gens.join(", ")) };
        let needs = if self.impure.contains(key) { " needs { typo.Sys }" } else { "" };
        let arrow = if r == "()" { String::new() } else { format!(" -> {r}") };
        let body = if r.starts_with("view ") { let who = "this"; format!("{{\n    assert false\n    {name}({who})\n}}") } else { "{ typo.todo() }".into() };
        format!("pub fn {name}{g}({}){arrow}{needs}{fails} {body}\n", ps.join(", "))
    }
}
fn prim(t: &Type) -> bool { matches!(t.to_token_stream().to_string().as_str(), "usize" | "u64" | "u32" | "u16" | "u8" | "i64" | "i32" | "i16" | "i8" | "isize" | "u128" | "i128" | "bool" | "char" | "f64" | "f32" | "Duration" | "Instant" | "SystemTime") }

#[derive(Clone)]
struct Ctx { ns: String, generics: HashMap<String, String>, self_ty: Option<String> }

fn derives(attrs: &[Attribute]) -> Vec<String> {
    let mut out = vec![];
    for a in attrs { if a.path().is_ident("derive") { let _ = a.parse_nested_meta(|m| { out.push(m.path.segments.last().unwrap().ident.to_string()); Ok(()) }); } }
    out
}
fn derive_line(attrs: &[Attribute]) -> String {
    let d = derives(attrs); let mut o = vec![];
    for (r, b) in [("Copy", "Copy"), ("PartialEq", "Eq"), ("Debug", "Show")] { if d.iter().any(|x| x == r) { o.push(b) } }
    if o.is_empty() { String::new() } else { format!("@derive({}) ", o.join(", ")) }
}
fn docs(attrs: &[Attribute]) -> String {
    let mut o = String::new();
    for a in attrs { if a.path().is_ident("doc") { if let Meta::NameValue(n) = &a.meta { if let Expr::Lit(ExprLit { lit: Lit::Str(s), .. }) = &n.value { for l in s.value().lines() { writeln!(o, "///{}", l.trim_end()).unwrap() } } } } }
    o
}

struct Calls { names: HashSet<String>, seed: bool }
impl<'a> visit::Visit<'a> for Calls {
    fn visit_path(&mut self, p: &'a syn::Path) {
        let s: Vec<_> = p.segments.iter().map(|s| s.ident.to_string()).collect();
        let j = s.join("::");
        for k in ["fs", "Command", "thread", "File", "TcpStream", "TcpListener", "UnixStream", "UnixListener", "OnceLock", "Mutex", "mpsc", "OpenOptions"] { if s.iter().any(|x| x == k) { self.seed = true } }
        if j.contains("env::var") || j.contains("env::current") || j.contains("env::temp") || j.contains("Instant::now") || j.contains("SystemTime") || j.contains("getrandom") || j.contains("rustix") || j.contains("stdin") || j.contains("stdout") || j.contains("stderr") || j.contains("Atomic") { self.seed = true }
        if s.last().is_some_and(|x| x.len() > 2 && x.chars().all(|c| c.is_ascii_uppercase() || c == '_')) { self.names.insert(format!("static:{}", s.last().unwrap())); }
        self.names.insert(s.last().unwrap().clone());
        if s.len() > 1 { self.names.insert(format!("{}::{}", s[s.len() - 2], s[s.len() - 1])); }
        visit::visit_path(self, p)
    }
    fn visit_expr_method_call(&mut self, m: &'a ExprMethodCall) {
        let n = m.method.to_string();
        if ["elapsed", "exists", "is_file", "is_dir", "canonicalize", "metadata", "read_dir", "symlink_metadata", "is_symlink", "spawn", "flush", "write_all", "read_to_string", "read_to_end", "read_line", "store", "fetch_add", "swap", "lock", "recv", "recv_timeout", "try_recv", "borrow_mut", "wait_timeout", "is_terminal", "get_or_init"].contains(&n.as_str()) { self.seed = true }
        self.names.insert(format!(".{n}"));
        visit::visit_expr_method_call(self, m)
    }
    fn visit_macro(&mut self, m: &'a Macro) {
        let n = m.path.segments.last().unwrap().ident.to_string();
        if n.contains("print") { self.seed = true }
        if let Ok(a) = m.parse_body_with(punctuated::Punctuated::<Expr, Token![,]>::parse_terminated) { for e in &a { self.visit_expr(e) } }
    }
}

fn main() {
    let a: Vec<String> = std::env::args().collect();
    let root = Path::new(&a[1]).join("src");
    let out = Path::new(&a[2]);
    let mut mods = BTreeMap::new();
    walk(&root, &root, &mut mods);
    let mut g = Gen { mods, aliases: HashMap::new(), generic_arity: HashMap::new(), impure: HashSet::new(), cells: BTreeMap::new(), chans: BTreeMap::new(), notes: vec![] };
    // aliases, arity, and the purity graph
    let (mut calls, mut by_name): (HashMap<String, Calls>, HashMap<String, Vec<String>>) = Default::default();
    let mut statics: HashSet<String> = HashSet::new();
    for (ns, m) in &g.mods { for it in &m.items { match it {
        Item::Type(t) => { g.aliases.insert(format!("{ns}.{}", t.ident), (ns.clone(), t.clone())); }
        Item::Struct(s) => { g.generic_arity.insert(format!("{ns}.{}", s.ident), s.generics.type_params().count()); }
        Item::Enum(s) => { g.generic_arity.insert(format!("{ns}.{}", s.ident), s.generics.type_params().count()); }
        Item::Static(s) => { let t = s.ty.to_token_stream().to_string(); if ["Mutex", "Atomic", "Lock", "Cell"].iter().any(|k| t.contains(k)) { statics.insert(s.ident.to_string()); } }
        Item::Fn(f) => { let k = format!("{ns}.{}", f.sig.ident); let mut c = Calls { names: HashSet::new(), seed: false }; visit::Visit::visit_block(&mut c, &f.block); calls.insert(k.clone(), c); by_name.entry(f.sig.ident.to_string()).or_default().push(k); }
        Item::Impl(im) => { let o = type_name(&im.self_ty); for x in &im.items { if let ImplItem::Fn(f) = x { let k = format!("{ns}.{o}.{}", f.sig.ident); let mut c = Calls { names: HashSet::new(), seed: false }; visit::Visit::visit_block(&mut c, &f.block); calls.insert(k.clone(), c); by_name.entry(format!(".{}", f.sig.ident)).or_default().push(k.clone()); by_name.entry(format!("{o}::{}", f.sig.ident)).or_default().push(k); } } }
        _ => {}
    } } }
    const COMMON: &[&str] = &["new", "get", "push", "len", "insert", "remove", "next", "clone", "default", "from", "take", "clear", "is_empty", "contains", "text", "name", "id", "iter", "lines", "parse", "drop", "fmt", "eq", "write", "read", "set", "find", "send", "run", "update", "finish", "close", "start", "render", "title", "value", "key", "end", "poll", "extend", "join", "split", "map", "reset", "stop", "path", "kind", "status", "add", "append"];
    for (k, c) in &calls { if c.seed || c.names.iter().any(|n| n.strip_prefix("static:").is_some_and(|s| statics.contains(s))) { g.impure.insert(k.clone()); } }
    loop {
        let mut add = vec![];
        for (k, c) in &calls { if g.impure.contains(k) { continue }
            let hit = c.names.iter().any(|n| {
                if n.trim_start_matches('.') != n.as_str() && COMMON.contains(&n.trim_start_matches('.')) { return false }
                by_name.get(n).is_some_and(|v| if n.starts_with('.') { v.iter().all(|x| g.impure.contains(x)) } else { v.iter().any(|x| g.impure.contains(x)) })
            });
            if hit { add.push(k.clone()) } }
        if add.is_empty() { break } g.impure.extend(add);
    }
    let names: Vec<String> = g.mods.keys().cloned().collect();
    let mut files: BTreeMap<String, String> = BTreeMap::new();
    let mut world_statics = String::new();
    let mut seen = BTreeSet::new();
    for ns in names {
        let items = std::mem::take(&mut g.mods.get_mut(&ns).unwrap().items);
        let rel = g.mods[&ns].rel.clone();
        let mut o = String::new();
        let bns = ns.split('.').map(id).collect::<Vec<_>>().join(".");
        writeln!(o, "namespace {bns}\n").unwrap();
        for it in &items {
            let c = Ctx { ns: ns.clone(), generics: HashMap::new(), self_ty: None };
            match it {
                Item::Struct(s) => {
                    let mut c = c; let gs: Vec<String> = s.generics.type_params().map(|p| p.ident.to_string()).collect(); for x in &gs { c.generics.insert(x.clone(), x.clone()); }
                    let gt = if gs.is_empty() { String::new() } else { format!("<{}>", gs.join(", ")) };
                    writeln!(o, "{}{}pub struct {}{gt} {{", docs(&s.attrs), derive_line(&s.attrs), s.ident).unwrap();
                    for (i, f) in s.fields.iter().enumerate() { if is_test(&f.attrs) { continue } let n = f.ident.as_ref().map(|x| id(&x.to_string())).unwrap_or(format!("v{i}")); let t = g.ty(&f.ty, &c); for l in docs(&f.attrs).lines() { writeln!(o, "    {l}").unwrap() } writeln!(o, "    {n}: {t}").unwrap() }
                    writeln!(o, "}}\n").unwrap();
                }
                Item::Enum(s) => {
                    let mut c = c; let gs: Vec<String> = s.generics.type_params().map(|p| p.ident.to_string()).collect(); for x in &gs { c.generics.insert(x.clone(), x.clone()); }
                    let gt = if gs.is_empty() { String::new() } else { format!("<{}>", gs.join(", ")) };
                    writeln!(o, "{}{}pub enum {}{gt} {{", docs(&s.attrs), derive_line(&s.attrs), s.ident).unwrap();
                    for v in &s.variants { if is_test(&v.attrs) { continue }
                        for l in docs(&v.attrs).lines() { writeln!(o, "    {l}").unwrap() }
                        match &v.fields { Fields::Unit => writeln!(o, "    {}", v.ident).unwrap(),
                            Fields::Unnamed(u) => { let t: Vec<_> = u.unnamed.iter().map(|f| g.ty(&f.ty, &c)).collect(); writeln!(o, "    {}({})", v.ident, t.join(", ")).unwrap() }
                            Fields::Named(u) => { let t: Vec<_> = u.named.iter().map(|f| format!("{}: {}", id(&f.ident.as_ref().unwrap().to_string()), g.ty(&f.ty, &c))).collect(); writeln!(o, "    {} {{ {} }}", v.ident, t.join(", ")).unwrap() } } }
                    writeln!(o, "}}\n").unwrap();
                }
                Item::Fn(f) if !matches!(f.vis, Visibility::Inherited) => { let k = format!("{ns}.{}", f.sig.ident); if seen.insert(k.clone()) { o.push_str(&docs(&f.attrs)); o.push_str(&g.sig(&f.sig, &c, None, &k)); o.push('\n') } }
                Item::Impl(im) => {
                    let mut c = c; let gs: Vec<String> = im.generics.type_params().map(|p| p.ident.to_string()).collect(); for x in &gs { c.generics.insert(x.clone(), x.clone()); }
                    let owner = type_name(&im.self_ty); let st = g.ty(&im.self_ty, &c);
                    let Some((tns, _)) = st.rsplit_once('.') else { g.notes.push(format!("{ns}: impl on {st}")); continue };
                    if tns.split('<').next().unwrap() != bns { g.notes.push(format!("{ns}: impl for foreign {st}")); continue }
                    c.self_ty = Some(st.clone());
                    let tr = im.trait_.as_ref().map(|t| t.1.segments.last().unwrap().clone());
                    for x in &im.items { if let ImplItem::Fn(f) = x { if is_test(&f.attrs) || (tr.is_none() && matches!(f.vis, Visibility::Inherited)) { continue }
                        let k = format!("{ns}.{owner}.{}", f.sig.ident); let mut s = f.sig.clone();
                        if let Some(t) = &tr { match t.ident.to_string().as_str() {
                            "Display" => { let l = format!("{ns}.{owner}.display"); if seen.insert(l) { writeln!(o, "pub fn {owner}.display(this: {st}) -> str {{ typo.todo() }}\n").unwrap() } continue }
                            "Debug" | "Clone" | "PartialEq" | "Eq" | "Hash" | "Error" => continue,
                            "Drop" => s.ident = Ident::new("dispose", s.ident.span()),
                            "From" | "TryFrom" => { let a = g.args(&t.arguments, &c); let n = Gen::short(a.first().map(|s| s.as_str()).unwrap_or("x")).to_lowercase(); s.ident = Ident::new(&format!("from_{n}"), s.ident.span()) }
                            _ => {} } }
                        if !gs.is_empty() { g.notes.push(format!("{ns}: generic impl {st}.{}", s.ident)); continue }
                        if seen.insert(format!("{ns}.{owner}.{}", s.ident)) { o.push_str(&docs(&f.attrs)); o.push_str(&g.sig(&s, &c, Some(&owner), &k)); o.push('\n') }
                    } }
                }
                Item::Const(k) if !matches!(k.vis, Visibility::Inherited) => { let t = g.ty(&k.ty, &c); let e = k.expr.to_token_stream().to_string().replace("\\'", "'"); let simple = matches!(&*k.expr, Expr::Lit(_)) && !t.starts_with("typo."); if simple { let e = if let Expr::Lit(ExprLit { lit: Lit::Str(v), .. }) = &*k.expr { blood_str(&v.value()) } else { e }; writeln!(o, "{}pub const {}: {t} = {e}\n", docs(&k.attrs), k.ident).unwrap() } else { writeln!(o, "// TODO const {}: {t} = {}\n", k.ident, e.replace('\n', " ").chars().take(160).collect::<String>()).unwrap() } }
                Item::Static(s) => { let t = g.ty(&s.ty, &c); writeln!(o, "// TODO static {}: {t}\n", s.ident).unwrap(); if t.starts_with("typo.world.") || t.starts_with("typo.rt.Flag") || t.starts_with("typo.rt.Counter") { writeln!(world_statics, "{ns} {} {t}", s.ident).unwrap() } }
                Item::Trait(t) => { g.notes.push(format!("{ns}: trait {}", t.ident)); writeln!(o, "/// TODO: closed enum over the implementations of the Rust trait.\npub struct {} {{ tag: u64 }}\n", t.ident).unwrap() }
                _ => {}
            }
        }
        let file = rel.trim_end_matches(".rs").trim_end_matches("/mod").to_owned();
        let e = files.entry(file).or_default(); if !e.is_empty() { e.push('\n') } e.push_str(&o);
    }
    for (f, s) in &files { let p = out.join(format!("{f}.blood")); std::fs::create_dir_all(p.parent().unwrap()).unwrap(); std::fs::write(p, s).unwrap() }
    // shared-state handles
    let mut w = String::from("/// The tables behind shared handles: one for each Rust `Mutex<T>` or channel type.\n/// A handle is a Copy index, so cloning a struct that holds one shares the value, like `Arc`.\n/// First written by tools/stubgen; add a type here when a module needs another one.\nnamespace typo.world\n\npub struct Tables {\n");
    for (t, n) in &g.cells { writeln!(w, "    {}: Vec<typo.rt.Slot<{t}>> = []", snake(n)).unwrap() }
    for (t, n) in &g.chans { writeln!(w, "    {}: Vec<typo.rt.Queue<{t}>> = []", snake(n)).unwrap() }
    w.push_str("}\n\n");
    for (t, n) in &g.cells { w.push_str(&CELL.replace("@T", t).replace("@N", n).replace("@F", &snake(n))) }
    for (t, n) in &g.chans { w.push_str(&CHAN.replace("@T", t).replace("@N", n).replace("@F", &snake(n))) }
    std::fs::write(out.join("world.blood"), w).unwrap();
    std::fs::write(out.join("STATICS.txt"), world_statics).unwrap();
    g.notes.sort(); g.notes.dedup();
    std::fs::write(out.join("NOTES.txt"), g.notes.join("\n")).unwrap();
    eprintln!("{} files, {} cells, {} channels, {} notes, {}/{} impure", files.len(), g.cells.len(), g.chans.len(), g.notes.len(), g.impure.len(), calls.len());
}
const CELL: &str = "/// Shared `@T`.
@derive(Copy, Eq, Show) pub struct @N { id: u64 }
pub fn @N.new(move value: @T) -> @N needs { typo.rt.Rt } {
    let ws = typo.rt.Rt.take()
    ws[0].tables.@F.push(typo.rt.Slot { value: Option.Some(move value) })
    let id = ws[0].tables.@F.len() - 1
    typo.rt.Rt.put(move ws)
    @N { id }
}
priv fn @N.lock(this: @N) -> @T needs { typo.rt.Rt } {
    loop {
        let ws = typo.rt.Rt.take()
        let got = std.mem.replace(mut ws[0].tables.@F[this.id].value, Option.None)
        if got.is_some() {
            typo.rt.Rt.put(move ws)
            if move got is .Some(v) { return move v }
            continue()
        }
        let slot = typo.rt.slot_take(mut ws[0])
        ws[0].tables.@F[this.id].waiters.push(slot)
        typo.rt.Rt.put(move ws)
        let _ = typo.rt.park(slot, typo.rt.FOREVER) { mut w => typo.rt.unqueue(mut w.tables.@F[this.id].waiters, slot) }
        continue()
    }
}
priv fn @N.unlock(this: @N, move value: @T) needs { typo.rt.Rt } {
    let ws = typo.rt.Rt.take()
    ws[0].tables.@F[this.id].value = Option.Some(move value)
    let next = (try ws[0].tables.@F[this.id].waiters.pop()).ok()
    typo.rt.Rt.put(move ws)
    if next is .Some(s) { typo.rt.Rt.unpark(s) }
}
/// Runs `f` with the value locked.
pub fn @N.with<R>(this: @N, f: (mut @T) -> R from { f } fails E) -> R needs { typo.rt.Rt } fails E {
    let v = @N.lock(this)
    defer @N.unlock(this, move v)
    f(mut v)?
}
/// A copy of the value.
pub fn @N.get(this: @N) -> @T needs { typo.rt.Rt } { this.with { mut v => v.clone() } }
pub fn @N.set(this: @N, move value: @T) needs { typo.rt.Rt } {
    let _ = @N.lock(this)
    @N.unlock(this, move value)
}

";
const CHAN: &str = "/// Channel of `@T`; both ends are this handle.
@derive(Copy, Eq, Show) pub struct @N { id: u64 }
pub fn @N.new() -> @N needs { typo.rt.Rt } {
    typo.rt.with_world { mut w =>
        w.tables.@F.push(typo.rt.Queue {})
        @N { id: w.tables.@F.len() - 1 }
    }
}
/// False when the channel is closed.
pub fn @N.send(this: @N, move value: @T) -> bool needs { typo.rt.Rt } {
    let ws = typo.rt.Rt.take()
    if ws[0].tables.@F[this.id].closed {
        typo.rt.Rt.put(move ws)
        return false
    }
    ws[0].tables.@F[this.id].items.push_back(move value)
    let next = (try ws[0].tables.@F[this.id].waiters.pop()).ok()
    typo.rt.Rt.put(move ws)
    if next is .Some(s) { typo.rt.Rt.unpark(s) }
    true
}
pub fn @N.try_recv(this: @N) -> Result<@T, typo.rt.TryRecv> needs { typo.rt.Rt } {
    let ws = typo.rt.Rt.take()
    let got = (try ws[0].tables.@F[this.id].items.pop_front()).ok()
    let closed = ws[0].tables.@F[this.id].closed
    typo.rt.Rt.put(move ws)
    match move got {
        .Some(v) => .Ok(move v)
        .None => .Err(if closed { typo.rt.TryRecv.Disconnected } else { typo.rt.TryRecv.Empty })
    }
}
/// Waits up to `ns`; `Empty` when the time ran out, `Disconnected` when closed and drained.
pub fn @N.recv_timeout(this: @N, ns: u64) -> Result<@T, typo.rt.TryRecv> needs { typo.rt.Rt, std.sys.Clock } {
    let start = std.sys.Clock.now()
    loop {
        let got = this.try_recv()
        if !(got is .Err(.Empty)) { return move got }
        let spent = std.sys.Clock.now() - start
        if spent >= ns { return .Err(.Empty) }
        let slot = typo.rt.with_world { mut w =>
            if !w.tables.@F[this.id].items.is_empty() || w.tables.@F[this.id].closed { Option.None } else {
                let s = typo.rt.slot_take(mut w)
                w.tables.@F[this.id].waiters.push(s)
                Option.Some(s)
            }
        }
        if slot is .Some(s) {
            let _ = typo.rt.park(s, ns - spent) { mut w => typo.rt.unqueue(mut w.tables.@F[this.id].waiters, s) }
        }
        continue()
    }
}
/// Waits for a value; `None` when the channel is closed and drained.
pub fn @N.recv(this: @N) -> Option<@T> needs { typo.rt.Rt, std.sys.Clock } { this.recv_timeout(typo.rt.FOREVER).ok() }
/// Call this where Rust drops the last sender or the receiver.
pub fn @N.close(this: @N) needs { typo.rt.Rt } {
    let ready = typo.rt.with_world { mut w =>
        w.tables.@F[this.id].closed = true
        std.mem.replace(mut w.tables.@F[this.id].waiters, [])
    }
    for s in ready { typo.rt.Rt.unpark(s) }
}

";
fn blood_str(s: &str) -> String {
    let mut o = String::from("\"");
    for c in s.chars() { match c { '"' => o.push_str("\\\""), '\\' => o.push_str("\\\\"), '\n' => o.push_str("\\n"), '\t' => o.push_str("\\t"), '\r' => o.push_str("\\r"), '$' => o.push_str("$$"), c if (c as u32) < 32 || c as u32 == 127 => o.push_str(&format!("\\u{{{:x}}}", c as u32)), c => o.push(c) } }
    o.push('"'); o
}
fn snake(s: &str) -> String { let mut o = String::new(); for (i, c) in s.chars().enumerate() { if c.is_uppercase() { if i > 0 { o.push('_') } o.extend(c.to_lowercase()) } else { o.push(c) } } o }
fn type_name(t: &Type) -> String { match t { Type::Path(p) => p.path.segments.last().unwrap().ident.to_string(), Type::Reference(r) => type_name(&r.elem), _ => "X".into() } }
