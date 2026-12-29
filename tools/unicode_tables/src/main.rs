//! Writes src/crates/unicode_data.blood from the crates bloodtype uses.
//!
//! usage: cargo run --release --manifest-path tools/unicode_tables/Cargo.toml -- src/crates/unicode_data.blood
//!
//! A table is a `str` of fixed-width records. A digit is one byte, 48 + six bits, most significant first.
use icu_collator::provider::{CollationData, CollationDiacriticsV1, CollationJamoV1, CollationRootV1};
use icu_collections::char16trie::{Char16TrieIterator, TrieResult};
use icu_properties::props::{GeneralCategory, Ideographic, LineBreak, Script, WordBreak};
use icu_properties::script::ScriptWithExtensions;
use icu_properties::{CodePointMapData, CodePointSetData};
use icu_provider::prelude::*;
use icu_segmenter::provider::{SegmenterBreakWordV1, SegmenterDictionaryAutoV1, SegmenterDictionaryExtendedV1};
use std::collections::{BTreeMap, BTreeSet};
use unicode_normalization::UnicodeNormalization;

fn digits(out: &mut String, value: u64, n: u32) {
    assert!(6 * n >= 64 || value >> (6 * n) == 0, "{value} does not fit {n} digits");
    for i in (0..n).rev() {
        out.push((48 + ((value >> (6 * i)) & 63)) as u8 as char);
    }
}

struct Out(String);

impl Out {
    fn table(&mut self, name: &str, data: &str) {
        self.0 += &format!("pub const {name}: str = r\"{data}\"\n");
    }
    fn number(&mut self, name: &str, value: u64) {
        self.0 += &format!("pub const {name}: u64 = {value}\n");
    }
    /// Records of (first code point: 4 digits, value: `width` digits), one for each run of equal values.
    fn runs(&mut self, name: &str, width: u32, value: impl Fn(u32) -> u64) {
        let (mut data, mut last) = (String::new(), None);
        for c in 0..=0x10FFFF {
            let v = value(c);
            if last != Some(v) {
                digits(&mut data, c as u64, 4);
                digits(&mut data, v, width);
                last = Some(v);
            }
        }
        self.table(name, &data);
    }
}

fn chars() -> impl Iterator<Item = char> {
    (0..=0x10FFFF).filter_map(char::from_u32)
}

fn properties(out: &mut Out) {
    let gc = CodePointMapData::<GeneralCategory>::new();
    out.runs("GENERAL_CATEGORY", 1, |c| gc.get32(c) as u64);
    let extensions = ScriptWithExtensions::new();
    let script = CodePointMapData::<Script>::new();
    let ideographic = CodePointSetData::new::<Ideographic>();
    let word = CodePointMapData::<WordBreak>::new();
    let line = CodePointMapData::<LineBreak>::new();
    let wanted = [Script::Han, Script::Hiragana, Script::Katakana, Script::Hangul, Script::Bopomofo];
    out.runs("SCRIPTS", 1, |c| {
        let mut mask = 0;
        for (bit, s) in wanted.iter().enumerate() {
            if extensions.has_script32(c, *s) {
                mask |= 1 << bit;
            }
        }
        mask | u64::from(script.get32(c) == Script::Hiragana) << 5
    });
    out.runs("WORD_PROPERTIES", 1, |c| {
        u64::from(ideographic.contains32(c))
            | u64::from(word.get32(c) == WordBreak::Katakana) << 1
            | u64::from(line.get32(c) == LineBreak::ComplexContext) << 2
            | u64::from(char::from_u32(c).is_some_and(char::is_alphabetic)) << 3
    });
}

fn normalization(out: &mut Out) {
    out.runs("COMBINING_CLASS", 2, |c| {
        char::from_u32(c).map_or(0, |c| u64::from(unicode_normalization::char::canonical_combining_class(c)))
    });
    out.runs("COMBINING_MARK", 1, |c| char::from_u32(c).map_or(0, |c| u64::from(unicode_normalization::char::is_combining_mark(c))));
    // Hangul syllables are computed.
    let syllable = |c: char| ('\u{AC00}'..='\u{D7A3}').contains(&c);
    let (mut index, mut pool, mut compat_index) = (String::new(), Vec::new(), String::new());
    let decomposition = |index: &mut String, pool: &mut Vec<char>, c: char, d: &[char]| {
        digits(index, c as u64, 4);
        digits(index, pool.len() as u64, 3);
        digits(index, d.len() as u64, 1);
        pool.extend_from_slice(d);
    };
    let mut seconds = BTreeSet::new();
    for c in chars().filter(|&c| !syllable(c)) {
        let nfd: Vec<char> = std::iter::once(c).nfd().collect();
        let nfkd: Vec<char> = std::iter::once(c).nfkd().collect();
        if nfd != [c] {
            decomposition(&mut index, &mut pool, c, &nfd);
            seconds.extend(nfd[1..].iter().copied());
        }
        if nfkd != nfd {
            decomposition(&mut compat_index, &mut pool, c, &nfkd);
            seconds.extend(nfkd[1..].iter().copied());
        }
    }
    let mut compositions = String::new();
    for a in chars() {
        for &b in &seconds {
            // Jamo are composed by arithmetic.
            if ('\u{1100}'..='\u{11FF}').contains(&a) || syllable(a) {
                continue;
            }
            if let Some(c) = unicode_normalization::char::compose(a, b) {
                digits(&mut compositions, a as u64, 4);
                digits(&mut compositions, b as u64, 4);
                digits(&mut compositions, c as u64, 4);
            }
        }
    }
    let mut packed = String::new();
    for c in pool {
        digits(&mut packed, c as u64, 4);
    }
    out.table("NFD_INDEX", &index);
    out.table("NFKD_INDEX", &compat_index);
    out.table("DECOMPOSED", &packed);
    out.table("COMPOSITIONS", &compositions);
}

fn segmenter(out: &mut Out) {
    let response: DataResponse<SegmenterBreakWordV1> = icu_segmenter::provider::Baked.load(Default::default()).unwrap();
    let data = response.payload.get();
    out.runs("BREAK_PROPERTY", 2, |c| u64::from(data.property_table.get32(c)));
    for (name, bytes) in [("BREAK_STATES", data.break_state_table.as_bytes()), ("WORD_TYPES", data.word_type_table.as_bytes())] {
        let mut s = String::new();
        for &b in bytes {
            digits(&mut s, u64::from(b), 2);
        }
        out.table(name, &s);
    }
    out.number("PROPERTY_COUNT", data.property_count.into());
    out.number("LAST_CODEPOINT_PROPERTY", data.last_codepoint_property.into());
    out.number("SOT_PROPERTY", data.sot_property.into());
    out.number("EOT_PROPERTY", data.eot_property.into());
    out.number("COMPLEX_PROPERTY", data.complex_property.into());
    let request = |name: &'static str| DataRequest {
        id: DataIdentifierBorrowed::for_marker_attributes(DataMarkerAttributes::from_str_or_panic(name)),
        ..Default::default()
    };
    let mut dictionary = |name: &str, trie: &icu_segmenter::provider::UCharDictionaryBreakData| {
        let mut s = String::new();
        for unit in trie.trie_data.iter() {
            digits(&mut s, unit.into(), 3);
        }
        out.table(name, &s);
    };
    let cj: DataResponse<SegmenterDictionaryAutoV1> = icu_segmenter::provider::Baked.load(request("cjdict")).unwrap();
    dictionary("CJ_DICTIONARY", cj.payload.get());
    for (name, id) in [("THAI_DICTIONARY", "thaidict"), ("LAO_DICTIONARY", "laodict"), ("KHMER_DICTIONARY", "khmerdict"), ("BURMESE_DICTIONARY", "burmesedict")] {
        let r: DataResponse<SegmenterDictionaryExtendedV1> = icu_segmenter::provider::Baked.load(request(id)).unwrap();
        dictionary(name, r.payload.get());
    }
}

/// A collation element: primary, secondary, tertiary without case bits.
type Ce = (u32, u16, u16);

fn element(bits: u64) -> Ce {
    ((bits >> 32) as u32, (bits >> 16) as u16, bits as u16 & 0x3F3F)
}

/// The collation element of a CE32 that needs no table.
fn contained(ce32: u32) -> Option<Ce> {
    let low = (ce32 & 0xFF) as u64;
    let bits = u64::from(ce32);
    if low < 0xC0 {
        Some(element(((bits & 0xFFFF_0000) << 32) | ((bits & 0xFF00) << 16) | (low << 8)))
    } else if low & 0xF == 1 {
        Some(element(((bits - low) << 32) | 0x0500_0500))
    } else if low & 0xF == 2 {
        Some(element(u64::from(ce32 & 0xFFFF_FF00)))
    } else {
        None
    }
}

fn offset_primary(data_ce: u64, c: char) -> u32 {
    let p = (data_ce >> 32) as u32;
    let lower = data_ce as u32 as i32;
    let mut offset = ((c as i32) - (lower >> 8)) * (lower & 0x7F);
    offset += (((p >> 8) & 0xFF) as i32) - 2;
    let mut primary = (((offset % 254) + 2) as u32) << 8;
    offset /= 254;
    if lower & 0x80 != 0 {
        offset += (((p >> 16) & 0xFF) as i32) - 4;
        primary |= (((offset % 251) + 4) as u32) << 16;
        offset /= 251;
    } else {
        offset += (((p >> 16) & 0xFF) as i32) - 2;
        primary |= (((offset % 254) + 2) as u32) << 16;
        offset /= 254;
    }
    primary | ((p & 0xFF00_0000) + ((offset as u32) << 24))
}

struct Context<'a> {
    default: u32,
    units: &'a [u16],
}

fn context<'a>(units: &'a [u16], index: usize) -> Context<'a> {
    Context { default: (u32::from(units[index]) << 16) | u32::from(units[index + 1]), units: &units[index + 2..] }
}

/// Every string of a context trie, with its CE32.
fn walk(at: &Char16TrieIterator, alphabet: &[char], prefix: &mut Vec<char>, found: &mut Vec<(Vec<char>, u32)>) {
    assert!(prefix.len() < 8, "context too long");
    for &c in alphabet {
        let mut next = at.clone();
        let result = next.next(c);
        if result == TrieResult::NoMatch {
            continue;
        }
        prefix.push(c);
        if let TrieResult::FinalValue(v) | TrieResult::Intermediate(v) = result {
            found.push((prefix.clone(), v as u32));
        }
        if !matches!(result, TrieResult::FinalValue(_)) {
            walk(&next, alphabet, prefix, found);
        }
        prefix.pop();
    }
}

struct Collation<'a> {
    data: &'a CollationData<'a>,
    ces: Vec<u64>,
    ce32s: Vec<u32>,
    units: Vec<u16>,
}

impl Collation<'_> {
    /// The elements of a CE32 without contexts; `None` for the implicit weights Blood computes.
    fn expand(&self, ce32: u32, c: char) -> Option<Vec<Ce>> {
        if let Some(ce) = contained(ce32) {
            return Some(vec![ce]);
        }
        let index = (ce32 >> 13) as usize;
        let length = ((ce32 >> 8) & 31) as usize;
        Some(match ce32 & 0xF {
            5 => self.ce32s[index..index + length].iter().map(|&u| contained(u).unwrap()).collect(),
            6 => self.ces[index..index + length].iter().map(|&u| element(u)).collect(),
            10 => return self.expand(self.ce32s[index], c),
            11 => return self.expand(self.ce32s[0], c),
            14 => vec![element((u64::from(offset_primary(self.ces[index], c)) << 32) | 0x0500_0500)],
            15 => return None,
            tag => panic!("tag {tag} of U+{:04X}", c as u32),
        })
    }

    fn trie(&self, units: &[u16]) -> Vec<(Vec<char>, u32)> {
        use icu_collections::char16trie::Char16Trie;
        let trie = Char16Trie::new(zerovec::ZeroVec::alloc_from_slice(units));
        let alphabet: Vec<char> = chars().filter(|&c| (c as u32) < 0x30000).collect();
        let mut found = Vec::new();
        walk(&trie.iter(), &alphabet, &mut Vec::new(), &mut found);
        found
    }
}

fn collator(out: &mut Out) {
    let response: DataResponse<CollationRootV1> = icu_collator::provider::Baked.load(Default::default()).unwrap();
    let data = response.payload.get();
    let collation = Collation {
        data,
        ces: data.ces.iter().collect(),
        ce32s: data.ce32s.iter().collect(),
        units: data.contexts.iter().collect(),
    };
    let mut pool = String::new();
    let mut pooled: BTreeMap<Vec<Ce>, usize> = BTreeMap::new();
    let mut place = |ces: &[Ce]| {
        *pooled.entry(ces.to_vec()).or_insert_with(|| {
            let at = pool.len() / 12;
            for &(p, s, t) in ces {
                digits(&mut pool, p.into(), 6);
                digits(&mut pool, s.into(), 3);
                digits(&mut pool, t.into(), 3);
            }
            at
        })
    };
    // ICU4X keeps the combining diacritics and the conjoining jamo in tables of their own.
    let diacritics: DataResponse<CollationDiacriticsV1> = icu_collator::provider::Baked.load(Default::default()).unwrap();
    let secondaries: Vec<u16> = diacritics.payload.get().secondaries.iter().collect();
    let jamo: DataResponse<CollationJamoV1> = icu_collator::provider::Baked.load(Default::default()).unwrap();
    let jamo: Vec<u32> = jamo.payload.get().ce32s.iter().collect();
    // Records: code point 4, pool offset 4, length 1.
    let mut singles = String::new();
    // Records: code point 4, prefix flag 1, suffix length 1, suffix 7 code points of 4, pool offset 4, length 1.
    let mut contexts = String::new();
    let mut starts = BTreeSet::new();
    // Records: first code point 4, last code point 4, the data element 11.
    let mut offsets: Vec<(u32, u32, u64)> = Vec::new();
    for c in chars() {
        // The text is in NFD when it is looked up.
        if std::iter::once(c).nfd().ne([c]) {
            continue;
        }
        let mut ce32 = collation.data.trie.get(c);
        if let Some(&secondary) = (c as usize).checked_sub(0x300).and_then(|i| secondaries.get(i)) {
            digits(&mut singles, c as u64, 4);
            digits(&mut singles, place(&[(0, secondary, 0x0500)]) as u64, 4);
            digits(&mut singles, 1, 1);
            continue;
        }
        if let Some(&own) = (c as usize).checked_sub(0x1100).and_then(|i| jamo.get(i)) {
            ce32 = own;
        }
        let mut record = |contexts: &mut String, prefix: bool, suffix: &[char], ces: Vec<Ce>| {
            digits(contexts, c as u64, 4);
            digits(contexts, prefix.into(), 1);
            digits(contexts, suffix.len() as u64, 1);
            for i in 0..3 {
                digits(contexts, suffix.get(i).map_or(0, |&s| s as u64), 4);
            }
            assert!(suffix.len() <= 3, "context of {} at U+{:04X}", suffix.len(), c as u32);
            digits(contexts, place(&ces) as u64, 4);
            digits(contexts, ces.len() as u64, 1);
        };
        if ce32 & 0xFF >= 0xC0 && ce32 & 0xF == 8 {
            let at = context(&collation.units, (ce32 >> 13) as usize);
            for (before, value) in collation.trie(at.units) {
                record(&mut contexts, true, &before, collation.expand(value, c).expect("implicit prefix"));
                starts.insert(c);
            }
            ce32 = at.default;
        }
        if ce32 & 0xFF >= 0xC0 && ce32 & 0xF == 9 {
            let at = context(&collation.units, (ce32 >> 13) as usize);
            for (suffix, value) in collation.trie(at.units) {
                record(&mut contexts, false, &suffix, collation.expand(value, c).expect("implicit contraction"));
                starts.insert(c);
            }
            ce32 = at.default;
        }
        if ce32 & 0xFF >= 0xC0 && ce32 & 0xF == 14 {
            let data_ce = collation.ces[(ce32 >> 13) as usize];
            match offsets.last_mut() {
                Some((_, last, previous)) if *last + 1 == c as u32 && *previous == data_ce => *last += 1,
                _ => offsets.push((c as u32, c as u32, data_ce)),
            }
        } else if let Some(ces) = collation.expand(ce32, c) {
            digits(&mut singles, c as u64, 4);
            digits(&mut singles, place(&ces) as u64, 4);
            digits(&mut singles, ces.len() as u64, 1);
        }
    }
    eprintln!("collation: {} singles, {} contexts from {} characters", singles.len() / 9, contexts.len() / 23, starts.len());
    let mut ranges = String::new();
    for (first, last, data_ce) in offsets {
        digits(&mut ranges, first.into(), 4);
        digits(&mut ranges, last.into(), 4);
        digits(&mut ranges, data_ce, 11);
    }
    out.table("COLLATION_OFFSETS", &ranges);
    out.table("COLLATION_SINGLES", &singles);
    out.table("COLLATION_CONTEXTS", &contexts);
    out.table("COLLATION_ELEMENTS", &pool);
}

fn main() {
    let path = std::env::args().nth(1).expect("output path");
    let mut out = Out("/// Generated by tools/unicode_tables. Do not edit.\nnamespace bloodtype.crates.unicode_data\n\n".into());
    properties(&mut out);
    normalization(&mut out);
    segmenter(&mut out);
    collator(&mut out);
    std::fs::write(path, out.0).unwrap();
}
