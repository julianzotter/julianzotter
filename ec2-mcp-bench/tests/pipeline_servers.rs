//! Pipeline-Schritte mit externem MCP-Server (stdio): Gleichheit zu in-process, Allowlist, ENV-Expansion.
use ec2_mcp_bench::pipeline;

const EC2: &str = env!("CARGO_BIN_EXE_ec2-mcp");
const MANIFEST: &str = env!("CARGO_MANIFEST_DIR");

fn yaml(allow: &str) -> String {
    let inputs = std::fs::read_to_string(format!("{MANIFEST}/inputs/hbv_typ01_rev1_lV440.json")).unwrap();
    format!(r#"
pipeline: t
version: '0'
inputs: {inputs}
servers:
  ec2: {{command: "{EC2}", args: [], allow_tools: [{allow}]}}
steps:
  - id: local
    tool: hbv_tcc_beam
    args: {{system_id: $inputs.system_id, geometry: $inputs.geometry, kerven: $inputs.kerven, material: $inputs.material, lasten: $inputs.lasten}}
  - id: remote
    server: ec2
    tool: hbv_tcc_beam
    args: {{system_id: $inputs.system_id, geometry: $inputs.geometry, kerven: $inputs.kerven, material: $inputs.material, lasten: $inputs.lasten}}
asserts:
  - 'local.discrete.w_inst_mm == remote.discrete.w_inst_mm'
  - 'local.eta_max == remote.eta_max'
"#)
}

#[test]
fn external_server_equals_inprocess() {
    let p = pipeline::parse_yaml(&yaml("hbv_tcc_beam")).unwrap();
    let r = pipeline::run(&p, &pipeline::sandbox_engine()).unwrap();
    assert!(r.passed, "{:?}", r.asserts);
    assert_eq!(r.steps[0].output, r.steps[1].output, "stdio-MCP muss bit-identisch zu in-process sein");
    assert_eq!(r.steps[1].kind, "mcp:ec2/hbv_tcc_beam");
}

#[test]
fn allowlist_blocks_unlisted_tool() {
    let p = pipeline::parse_yaml(&yaml("ec2_flexure_singly_reinforced")).unwrap();
    let e = pipeline::run(&p, &pipeline::sandbox_engine()).unwrap_err();
    assert!(e.contains("nicht in allow_tools"), "{e}");
}

#[test]
fn env_expansion_fail_closed() {
    std::env::set_var("NEXUS_TEST_ROOT", "G:\\Meine Ablage\\_INDEX");
    assert_eq!(pipeline::expand_env("${env:NEXUS_TEST_ROOT}\\HBV").unwrap(), "G:\\Meine Ablage\\_INDEX\\HBV");
    assert!(pipeline::expand_env("${env:NEXUS_TEST_UNSET_42}").is_err());
}


#[test]
fn split_cmd_handles_quoted_windows_paths() {
    use ec2_mcp_bench::bench::split_cmd;
    assert_eq!(split_cmd(r#""C:\Program Files\Python313\python.exe" -I "C:\a b\ref.py""#).unwrap(),
               vec![r"C:\Program Files\Python313\python.exe", "-I", r"C:\a b\ref.py"]);
    assert_eq!(split_cmd("python3 -I ref.py").unwrap(), vec!["python3", "-I", "ref.py"]);
    assert!(split_cmd("\"offen").is_err());
}
