# Porting bloodtype from Rust to Blood

Source of truth: bloodtype v0.1.51, commit `2d41e563` (Rust). This repository is the Blood version of the
same program. Behaviour, text, file formats, exit codes and screens match the Rust program exactly.
The one intended difference is the default theme, which is `blood`.

## Layout

- `src/<path>.blood` ports `src/<path>.rs`. The namespace is `bloodtype.<path with dots>`.
- `src/rt.blood` is the runtime layer: shared state, threads, processes, files, sockets, time.
- `src/world.blood` holds the generated tables behind shared handles.
- `src/json.blood` is the JSON value (a port of bloodtype's `vendor/json`).
- `src/<path>_tests.blood` holds the ported unit tests of that module, one Blood `test` for each Rust
  `#[test]`, with the Rust function name as the test name.
- `tools/stubgen` generated the first version of every file. Never run it over ported files.

A body that is not ported yet is `{ bloodtype.todo() }`, which traps. Port by replacing it. Finish with no
`bloodtype.todo()` and no `// TODO` left in your files.

## Rules

1. Port the logic line by line. Keep function names, constants, strings and the order of side effects.
   Do not redesign, shorten, or skip a branch. Windows-only branches are not ported.
2. Never fake a result, never weaken or skip a test, never add a mode that pretends.
3. If a signature is wrong for its real use, fix it and its callers, and list it in the handoff.
4. Private Rust helpers become `priv fn` in the same namespace. Keep the Rust doc comments.
5. Secrets go through 0600 files or the environment, never through a command line.

## Type map

| Rust | Blood |
|---|---|
| `String`, `&str`, `Path`, `PathBuf`, `Cow<str>` | `str` (a value; `.clone()` where moved twice) |
| `char` | `u32` code point |
| `usize`, `isize` | `u64`, `i64`; arithmetic traps on overflow, so use saturating forms where Rust does |
| `&T`, `&mut T`, `T` parameter | `x: T`, `mut x: T`, `move x: T` |
| `Result<T, E>` | `-> T fails { E }`; a string error becomes `bloodtype.Error.new(text)` |
| `Result<T, ()>` | `Option<T>` |
| `Box<dyn Error>` | `bloodtype.Error { message, kind }`; test `kind` where Rust downcasts |
| `impl Fn(A) -> B` parameter | `f: (A) -> B from { f }` |
| callback that can fail | `f: (A) -> B from { f } fails E`, and `E` in the function's own row |
| stored callback, `dyn Trait` | an enum of the known implementations and one `call` function |
| `Arc<Mutex<T>>`, `static Mutex<T>` | `bloodtype.world.CellT`, a Copy handle; `cell.with { mut v => ... }` |
| `AtomicBool`, atomics, `Condvar` | `bloodtype.rt.Flag`, `bloodtype.rt.Counter`, `bloodtype.rt.Signal` |
| `mpsc` channel | `bloodtype.world.ChanT`; call `close()` where Rust drops the last sender |
| `thread::spawn` | a variant in the module's `Job` enum and `bloodtype.rt.spawn` |
| `thread::scope` | `scope { let t = fork { ... } ... }` |
| `impl Drop` | `dispose()`, called with `defer` where the Rust value goes out of scope |
| a function that touches the system | `needs { bloodtype.Sys }`; a pure function has no `needs` |

## JSON

`bloodtype.json` keeps insertion order and number text like the Rust crate. Read the top of `src/json.blood`.

| Rust | Blood |
|---|---|
| `json::parse(s)?`, `v.dump()`, `v.pretty(2)` | `bloodtype.json.parse(s)?`, `v.dump()`, `v.pretty(2)` |
| `v["a"]["b"].as_str()` | `v.at("a").at("b").as_str()` (borrows; missing reads as null) |
| `v["a"].clone()` | `v.at("a").value()` |
| `v["a"] == "x"` | `v.at("a").is("x")` |
| `object! { a: 1, b: x }` | `let o = bloodtype.json.object()`, `o.put("a", 1u64)`, `o.put("b", x)` |
| `array![..]` | `bloodtype.json.array(items)` |
| `v["a"]["b"] = x` | `v.edit("a") { mut a => a.put("b", x) }` |
| `for x in v.members()`, `v.entries()` | the same; each `x` is a borrowed value |

## Crates

| Rust crate | Blood |
|---|---|
| `base64` | `std.enc.base64_str`, `std.enc.base64_decode_vec` |
| `sha2`, `sha1`, hmac | `std.crypto.sha256`, `std.crypto.sha1`, `std.crypto.hmac_sha256` |
| `getrandom` | `std.sys.Random` |
| `url`, `percent_encoding` | `std.url` |
| `unicode_segmentation` graphemes | `std.text.next_grapheme`, `std.text.prev_grapheme` |
| widths, wrapping | `bloodtype.width`, `bloodtype.wrap` |
| `unicode_normalization`, `icu_*` | `bloodtype.crates.unicode` |
| `glob` | `bloodtype.crates.glob` |
| `jsonschema` | `bloodtype.crates.schema` |
| `yaml_rust` | `bloodtype.crates.yaml` |
| `pulldown_cmark` | `bloodtype.crates.cmark` |
| `similar` | `bloodtype.edit.diff` |
| `node_semver` | package `semver` |
| `image` (`image_codec`) | package `image` |
| `miniz_oxide`, `zstd` | `std.compress.deflate`, `std.compress.zstd` |
| `tungstenite` + `rustls` | `bloodtype.crates.socket` |
| `regex`, `regex_lite` | `bloodtype.rx` |
| `rustix`, `signal_hook`, `popol` | `bloodtype.rt.Posix`, `std.os.Libc`, `bloodtype.rt.Signal` |

`src/crates/` holds small ports of what Blood lacks. A module there that does not exist yet is being written:
call it by the names in this file and list the call in the handoff.

## Tests

Each test provides the system in its own body, because Blood wants it there:

    test "name" { provide { std.sys.Host, std.tasks.PoolTasks, std.os.Libc, std.sys.ProcSys, bloodtype.rt.Posix, bloodtype.rt.Rt.Live(bloodtype.rt.world(), bloodtype.rt.parks(), bloodtype.rt.tickets()) } { bloodtype.rt.run_test() { ... } } }

A test of pure code needs none of that. Built-in files are constants in `bloodtype.assets`; the binary ones are
base64, which `bloodtype.assets.bytes` decodes.

## Shared state

`src/world.blood` is written by `tools/world.py`. Never edit it. A new shared type is one line in
`tools/cells.txt` (`CellMyThing | bloodtype.x.MyThing`, or `ChanMyThing | ...`). A new Rust `static` is one line in
`tools/statics.txt` (`x.y.NAME | CellMyThing | <first value>`, handle `Flag`, `Counter` or `Signal` for those), then
run `python3 tools/world.py` and write `pub const NAME: bloodtype.world.CellMyThing = bloodtype.world.X_Y_NAME` in the module.
Where the first value needs the system, use an `Option` cell that starts as `Option.None` and fill it on first use.
A `static` regex needs no cell: call `bloodtype.rx.cached("...")` where it is used, and delete its TODO line.
`thread_local!` values are plain cells too; say so in the handoff if two threads really used them separately.

A thread body is a case of `bloodtype.jobs.Job` (src/jobs.blood): add one case and one arm.

`bloodtype.crates.socket` is done: `Conn` and `WebSocket` are linear and one thread owns them at a time. `bloodtype.edit.nfkc` has `nfkc`
and `is_combining_mark`.

## Text

`bloodtype.text` (src/text.blood) has Rust's `trim`, `trim_start`, `trim_end`, `words` (`split_whitespace`), `lines`, `find`,
`split_once`, `rsplit_once`, `strip_prefix`, `strip_suffix` and `take_chars`, for Unicode and with `Option` results.
Use it instead of writing these again.

## Traps

- The version is `bloodtype.VERSION`. A default provider reply is `bloodtype.stream.Stream.default()`.
- A stored callback is an enum of its known receivers with a `call`: see `bloodtype.events.Callback`, `bloodtype.agent.PermissionPrompter`,
  `bloodtype.bus.BusObserver`. A stored paint function is `bloodtype.session_picker.HeadStyle`. Replace any `bloodtype.rt.Callback` you meet the same way.
- A Rust `static LazyLock<Regex>` is `bloodtype.rx.cached("...")` (`cached_lite` for `regex_lite`). Libraries that are ready:
  `bloodtype.crates.{cmark, schema, glob, unicode, yaml, socket}`.
- A server that watches signals spawns its own job, calls `bloodtype.stop_on_signals` there and waits with `bloodtype.await_signals`;
  see `watch_signals` in src/acp_server.blood.

- `std::env::current_exe` is `std.os.self_path()`.
- `fs::canonicalize` is `bloodtype.rt.canonicalize` and `env::current_dir` is `bloodtype.rt.current_dir`. `Fs.resolve` also answers
  for a path that does not exist.
- A callback that `fails E` is refused (`undeclared_failure`) by a function that needs `std.tasks.Tasks`, so `bloodtype.Sys`
  leaves that service out. Start threads with `bloodtype.rt.spawn`; the few functions that `scope` or `fork` name it themselves.
- `std.sys.Fs.stat` and `Fs.exists` do not follow links. Rust's `metadata`, `is_dir`, `is_file` and `exists` do: use
  `std.sys.Fs.stat_follow_os`.
- `pub const`s hold no heap state. Zero-argument trailing closures are called `f() { ... }`.
- A failing call takes a fallback directly: `call() ?? value`, not `(try call()) ?? value`.
- Blood cannot edit an enum's content in place: `std.mem.replace` it out, change it, put it back.
- A struct may hold a `view`; a `view` of a constant cannot be returned.
- `Map.remove` moves the last entry into the hole. Use `shift_remove` where order matters.
- `mut` self calls need no marker, but arguments do: `f(mut x)`.

- `cell.with` holds that cell's lock, as a Rust guard does. Taking the same cell again inside deadlocks.
- A closure that captures can only be passed directly to a call. It cannot be stored.
- `fork` cannot capture a value that is not Copy. Send it through a channel or a cell.
- `$` starts interpolation in a string literal; write `$$` for a dollar sign.
- `pop`, `first` and similar calls raise `NotFound`: use `(try v.pop()).ok()` or `?? fallback`.
- A `.None` with no expected type needs the full name, `Option.None`.
- `.bytes()` does not exist on `str`: use `std.bytes.of_str(s)` or `s.byte(i)`.

## Checks

    export PATH="$HOME/.blood/bin:$PATH"
    blood check
    blood test --help

Look up std and package signatures in `~/.blood/toolchains/v0.0.24/share/skill/std.sig` and
`pkg.sig`, and language questions in `share/skill/references/`. Do not guess an API.
