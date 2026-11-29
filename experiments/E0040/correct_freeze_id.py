"""Copy the already frozen slate with corrected experiment provenance; no re-selection."""
import copy
import json
from datetime import datetime, timezone
from pathlib import Path
from run import ROOT, HERE, TARGET, digest, file_hash, write_new

cycle = ROOT / 'cycles' / TARGET / 'pre_draw'
old_path = cycle / 'gpt6_e0032_main_top10_v1.json'
new_path = cycle / 'gpt6_e0034_main_top10_v1.json'
old = json.loads(old_path.read_text(encoding='utf-8'))
assert datetime.now(timezone.utc).date().isoformat() < TARGET
assert not new_path.exists()
new = copy.deepcopy(old)
new.pop('payload_sha256_excluding_this_field')
new['experiment_id'] = 'E0034'
new['initial_numeric_freeze_at_utc'] = old['frozen_at_utc']
new['frozen_at_utc'] = datetime.now(timezone.utc).isoformat()
new['supersedes'] = str(old_path.relative_to(ROOT)).replace('\\', '/')
new['supersession_reason'] = 'Correct experiment ID collision with the independently maintained Astra E0032 package; identical slate, probabilities, parameters and replay scores.'
new['original_protocol_sha256'] = old['protocol_sha256']
new['original_code_sha256'] = old['code_sha256']
new['protocol_sha256'] = file_hash(HERE / 'protocol.json')
new['code_sha256'] = file_hash(HERE / 'run.py')
new['candidate_pool']['all_K13_lines_artifact'] = 'gpt6_e0034_k13_lines_v1.json'
new['comparison_note'] = 'Supersedes only the same-session E0032-labelled freeze for an ID correction. No numeric changes and no predictive supersession claim.'
assert new['portfolio'] == old['portfolio']
assert new['main_probability'] == old['main_probability']
assert new['powerball'] == old['powerball']
new['payload_sha256_excluding_this_field'] = digest(new)
for suffix in ('k13_lines', 'candidate_pool'):
    value = json.loads((cycle / f'gpt6_e0032_{suffix}_v1.json').read_text(encoding='utf-8'))
    write_new(cycle / f'gpt6_e0034_{suffix}_v1.json', value)
write_new(HERE / 'replay_results.json', json.loads((ROOT / 'experiments/E0032/replay_results.json').read_text(encoding='utf-8')))
write_new(new_path, new)
write_new(cycle / 'gpt6_e0032_main_top10_v1.status.json', {
    'status': 'superseded_pre_draw', 'reason': new['supersession_reason'],
    'superseded_at_utc': new['frozen_at_utc'], 'current_artifact': str(new_path.relative_to(ROOT)).replace('\\', '/'),
    'original_unchanged': True, 'numeric_lines_unchanged': True})
print(new_path)
