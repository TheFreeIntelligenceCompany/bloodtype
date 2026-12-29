//! Points the tests' `CARGO_BIN_EXE_bloodtype` at the Blood binary, or at `BLOODTYPE_BIN`.
fn main() {
    println!("cargo:rerun-if-env-changed=BLOODTYPE_BIN");
    let root = std::env::var("CARGO_MANIFEST_DIR").unwrap();
    let path = std::env::var("BLOODTYPE_BIN").unwrap_or_else(|_| format!("{root}/bloodtype"));
    println!("cargo:rustc-env=CARGO_BIN_EXE_bloodtype={path}");
}
