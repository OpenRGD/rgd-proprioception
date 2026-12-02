# PROP-FOUNDATION-01A — cross-owner review requests

Status: proposed, outgoing review requests only. No issue/comment in an upstream repository, response, acceptance or dependency pin is implied by this document.

## Reviewed source context

- Core: [canonical structure and cognitive-to-physical boundary](https://github.com/OpenRGD/openrgd/blob/afe1a831b950a4e6560f0285a0103fc4eaa343b7/STRUCTURE.md), [runtime separation](https://github.com/OpenRGD/openrgd/blob/afe1a831b950a4e6560f0285a0103fc4eaa343b7/docs/reconciliation/RUNTIME_BOUNDARY.md), [agent contract](https://github.com/OpenRGD/openrgd/blob/afe1a831b950a4e6560f0285a0103fc4eaa343b7/contracts/agent/v0.1.0/README.md).
- CAL: [joint/actuator model](https://github.com/OpenRGD/rgd-calibration/blob/45c579fc32d86ed9cf157d8ad673313db124d613/docs/CAL_SCHEMA_01E1_JOINT_MODEL.md), [typed session candidate #28](https://github.com/OpenRGD/rgd-calibration/pull/28) (reviewed head `0403841db42af4b08a69635eb559ee44a8e2d71c`).
- Console: [physical observation candidate](https://github.com/OpenRGD/rgd-console/blob/b331dd32415eeda0d107676920a6dea91170cc4f/docs/PHYSICAL-OBSERVATION-CONTRACT.md), [integrated candidate #24](https://github.com/OpenRGD/rgd-console/pull/24).
- RI: [responsibilities](https://github.com/OpenRGD/rgd-reality-ingress/blob/c5b65948414bdd650d4e5ac36b3a59106664a00e/README.md), [cross-owner reconciliation #17](https://github.com/OpenRGD/rgd-reality-ingress/pull/17).
- PERIPH: [architecture](https://github.com/OpenRGD/rgd-periph/blob/a36c2d7c42b0bb3f4b2e4c78b42b999be0fac6cd/README.md).
- EVOL: [CAL applicability #46](https://github.com/OpenRGD/openrgd/pull/46), [bitemporal candidate #53](https://github.com/OpenRGD/openrgd/pull/53).
- COG: [Core-B admission #6](https://github.com/OpenRGD/rgd-cognition/pull/6), [non-actuating supervisor #16](https://github.com/OpenRGD/rgd-cognition/pull/16).

These references are a review crosswalk, not installed or accepted dependency versions. PRs may evolve; recheck exact heads before implementation.

## Questions to resolve

| Request | Owner | Requested disposition |
| --- | --- | --- |
| PROP-CAL-01 | CAL | Identify accepted observation/estimate/calibration references and typed unit/frame semantics. Distinguish CAL parameter estimation from context-bound response assessment; classify historical range, deadband, hysteresis, quantum and timing studies without automatically importing values. |
| PROP-RI-01 | RI + PERIPH + adapters | Identify original/normalized joint evidence contract, explicit unavailable states and authorized access. Preserve native reference semantics and single acquisition owner; no new reader. |
| PROP-EVOL-01 | EVOL + Foundation | Identify exact body revision, component/joint binding and applicable calibration interfaces; preserve unresolved physical identity. |
| PROP-TIME-01 | Chronograf + Physics/History | Identify receipt and event-time reference domains, uncertainty, freshness/replay constraints and causal association. No parallel clock or history writer. |
| PROP-COG-01 | COG + MEMORY | Review a bounded, derived, non-authoritative body-knowledge consumer view; no cognitive admission or second store. |
| PROP-SOMATIC-01 | Core + Operation + Somatic + Motion | Identify realized-command/outcome evidence and the desired read-only body-response view. Reconcile translator, control-plane, projection and PREARM ownership separately; no watchdog or ARM authority in PROPRIO. |
| PROP-CONSOLE-01 | Console | Reuse existing Body Viewport and diagnostics; display observation versus estimate, quality, unknown and response discrepancies without recomputing physical authority. |
| PROP-MODULE-01 | Module Manager | Later review module ID, manifest and lifecycle once a pure implementation and acceptance exist. |

Each owner response should cite the exact source revision and contract maturity, indicate ACCEPT / CHANGE / HOLD (scope-specific), describe required conformance and identify blockers. Until reviewed, no consumer repin or operational adoption. 
