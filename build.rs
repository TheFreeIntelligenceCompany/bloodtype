//! Points the tests' `CARGO_BIN_EXE_typo` at the Blood binary, or at `TYPO_BIN`.
fn main() {
    println!("cargo:rerun-if-env-changed=TYPO_BIN");
    let root = std::env::var("CARGO_MANIFEST_DIR").unwrap();
    let path = std::env::var("TYPO_BIN").unwrap_or_else(|_| format!("{root}/typo"));
    println!("cargo:rustc-env=CARGO_BIN_EXE_typo={path}");
}
