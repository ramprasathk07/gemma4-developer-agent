"""Run the organizers' validate_directory + compile_submission on a submission.zip or an unpacked bundle folder (no inference)."""
import sys, zipfile, tempfile, asyncio
from pathlib import Path
from adk_submission import compile_submission, ModelRegistry, SubmissionLimits, GenerationConstraints, NumericRange
from adk_submission.discovery import validate_directory, discover_declared_models
from google.adk.models.base_llm import BaseLlm

src = Path(sys.argv[1])
if src.is_dir():
    pkg = src
else:
    pkg = Path(tempfile.mkdtemp())
    zipfile.ZipFile(src).extractall(pkg)
limits = SubmissionLimits(max_total_size_bytes=3 * 1024 ** 3, max_yaml_size_bytes=50 * 1024 ** 2,
                          max_skill_size_bytes=50 * 1024 ** 2, max_file_count=10000, max_yaml_files=1000,
                          max_instruction_chars=1000000, max_total_instruction_chars=10000000,
                          max_agents=500, max_sub_agent_depth=50, max_skills=1000, max_loop_iterations=500)
constraints = GenerationConstraints(allowed_fields=None, max_output_tokens=NumericRange(1, 32768),
                                    thinking_budget=NumericRange(0, 32768))

class CompilerOnlyModel(BaseLlm):
    async def generate_content_async(self, llm_request, stream=False):
        raise RuntimeError('compile only'); yield

def tool(**kw): raise RuntimeError('compile only')
TOOLS = ['run_command', 'read_file', 'edit_file', 'write_file', 'get_status', 'submit_patch',
         'get_code_neighbors', 'search_similar_code', 'get_code_subgraph']
sub = validate_directory(pkg, limits)
print('validate_directory: PASS files =', len(sub.all_files))
print('declared models:', discover_declared_models(pkg))
models = ModelRegistry()
for _m in ('gemma-4-31b-it-qat-w4a16-ct', 'gemma-4-12b-it-qat-w4a16-ct', 'gemma-4-e4b-it-qat-w4a16-ct', 'gemma-4-e2b-it-qat-w4a16-ct'):
    models.register(_m, CompilerOnlyModel(model='compile-only'))
agent = compile_submission(pkg, tool_registry={n: tool for n in TOOLS}, model_registry=models,
                           limits=limits, generation_constraints=constraints)
print('compile_submission: PASS name =', agent.name, '| tools =', len(agent.tools))
print('instruction chars =', len(agent.instruction))
# ADK injects session state into the instruction; render it like the harness would
from google.adk.utils import instructions_utils
from google.adk.agents.readonly_context import ReadonlyContext
from google.adk.sessions import InMemorySessionService
from google.adk.agents.invocation_context import InvocationContext
async def render():
    svc = InMemorySessionService()
    s = await svc.create_session(app_name='swegemma_eval', user_id='eval_user', state={'problem_description': 'x'})
    ic = InvocationContext(session_service=svc, invocation_id='i', agent=agent, session=s)
    return await instructions_utils.inject_session_state(agent.instruction, ReadonlyContext(ic))
out = asyncio.run(render())
assert out == agent.instruction, 'instruction changed by state injection'
print('session-state injection: PASS (instruction unchanged)')
print('gen config:', agent.generate_content_config)
