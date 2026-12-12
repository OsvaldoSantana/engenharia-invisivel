"""Local QA records: artifact-bound self-checks, never release authorization."""
from .contracts import check, validate

# Executable self-check subgates. Full editorial and release gates stay reserved.
# Other gates are reserved by specification and cannot be declared passed here.
REQUIRED = {'QG-PANEL-DESIGN': frozenset({'plan_frozen', 'balanced_exposure', 'unique_cards', 'blind_export'}),
            'QG-RADAR-DEDUP-SCREEN': frozenset({'pair_coverage', 'flags_quarantined', 'no_automatic_approval'}),
            'QG-RADAR-RESEARCH-TRIAGE': frozenset({'candidate_coverage', 'unknowns_preserved', 'originality_holds', 'queue_order', 'no_automatic_approval'}),
            'QG-KNOWLEDGE-PACK-CHECK': frozenset({'selection_binding','source_links','model_cases','limits_recorded','no_approval'}),
            'QG-KNOWLEDGE-HANDOFF-CHECK': frozenset({'claim_binding','additional_source_coverage','analytical_controls','restricted_handoff','no_approval'}),
            'QG-NARRATIVE-DRAFT-CHECK': frozenset({'upstream_binding','factual_payload_constant','treatment_distinctness','script_contract','nominal_duration','no_approval'}),
            'QG-NARRATIVE-PROVIDER-SIM': frozenset({'frozen_baseline','structured_responses','locked_core','simulated_budget','no_live_effect','no_approval'}),
            'QG-NARRATIVE-PROVIDER-LIVE-STRUCTURE': frozenset({'frozen_plan','workspace_bound','bounded_attempts','usage_recognized','proposals_reconstructed','no_release'}),
            'QG-RENDER-BENCHMARK-EVIDENCE': frozenset({'plan_frozen','run_coverage','state_trace','media_reinspection','no_release'}),
            'QG-PROCEDURAL-ASSET-CATALOG': frozenset({'catalog_bounds','origin_materials','science_binding','geometry_connections','reusable_instances','no_release'}),
            'QG-PROCEDURAL-MOTION-TRACE': frozenset({'catalog_binding','bounded_operations','frame_geometry','continuity','force_measure_binding','no_release'}),
            'QG-HYDROMECH-EXTENSION': frozenset({'catalog_version','port_geometry','isolation_semantics','pitch_kinematics','frame_continuity','no_release'}),
            'QG-SCENE-COMPILER-DRAFT': frozenset({'narrative_binding','asset_operation_binding','case_binding','complete_timeline','caption_coverage','no_release'}),
            'QG-VISUAL-DIRECTION-DRAFT': frozenset({'parent_binding','shot_caption_coverage','camera_envelope','continuity','claim_isolation','no_release'}),
            'QG-AUDIOVISUAL-CANDIDATE': frozenset({'parent_binding','voice_scope','measured_cues','sound_mix','fullhd_media','no_release'})}


def validate_report(report, *, expected_sha256):
    validate('qa_report', report)
    check(report['artifact_sha256'] == expected_sha256, 'QA artifact changed')
    ids = [c['id'] for c in report['criteria']]
    check(len(ids) == len(set(ids)), 'duplicate QA criterion')
    required = REQUIRED.get(report['gate_id'])
    if report['status'] == 'pass':
        check(required is not None and set(ids) == required, 'gate criteria not implemented or incomplete')
        check(report['review_kind'] == 'automated_self_check', 'independent evidence not supported by this validator')
        check(all(c['result'] == 'pass' for c in report['criteria']), 'unresolved QA criterion')
    return report


def panel_design_report(plan, *, frozen, balanced, unique, blind):
    flags = {'plan_frozen': frozen, 'balanced_exposure': balanced, 'unique_cards': unique, 'blind_export': blind}
    check(all(type(v) is bool for v in flags.values()), 'invalid QA flag')
    report = {'schema_version': 1, 'gate_id': 'QG-PANEL-DESIGN',
              'artifact_sha256': plan['plan_sha256'], 'review_kind': 'automated_self_check',
              'criteria': [{'id': k, 'result': 'pass' if v else 'fail', 'evidence': 'computed by local panel validator'} for k,v in flags.items()],
              'status': 'pass' if all(flags.values()) else 'blocked', 'release_authorized': False}
    return validate_report(report, expected_sha256=plan['plan_sha256'])
