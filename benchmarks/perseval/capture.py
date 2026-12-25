#!/usr/bin/env python3
"""Opt-in live MCP capture; no automatic calls, retries, or upload."""
import argparse, asyncio, importlib.metadata, json, time, sys
from datetime import datetime, timezone
from pathlib import Path
from evaluate import digest, validate_corpus
ROOT=Path(__file__).resolve().parent
ENDPOINT='https://app.mickael-umt.com/perseval/mcp'
def utc():return datetime.now(timezone.utc).isoformat()
def save(path,data):
    temp=path.with_name(path.name+'.tmp')
    with temp.open('x') as out:out.write(json.dumps(data,ensure_ascii=False,indent=2)+'\n')
    temp.replace(path)
async def run(args):
    from mcp import ClientSession
    from mcp.client.streamable_http import streamablehttp_client
    corpus=json.loads(args.corpus.read_text())
    cases=list(validate_corpus(corpus).values())
    selected=cases[args.offset:args.offset+args.max_cases]
    if len(selected)!=args.max_cases:raise ValueError('Requested range exceeds corpus')
    if args.output.exists() or args.output.with_name(args.output.name+'.tmp').exists():raise FileExistsError('Refuse to overwrite capture')
    manifest={'status':'INITIALIZING','endpoint':ENDPOINT,'corpus_sha256':digest(corpus),'started_at':utc(),'sdk_version':importlib.metadata.version('mcp'),
        'model_and_service_revision':args.service_revision,'selected_ids':[c['id'] for c in selected],'records':[],'publication_eligible':False}
    save(args.output,manifest)
    try:
        async with asyncio.timeout(args.session_timeout):
            async with streamablehttp_client(ENDPOINT) as streams:
                async with ClientSession(streams[0],streams[1]) as session:
                    init=(await session.initialize()).model_dump(mode='json',by_alias=True)
                    tools=(await session.list_tools()).model_dump(mode='json',by_alias=True)
                    manifest.update({'initialize_receipt':init,'tool_schema_sha256':digest(tools),'tool_schema_receipt':tools,'status':'RUNNING'})
                    available={t['name'] for t in tools['tools']}
                    save(args.output,manifest)
                    for c in selected:
                        tool='find_evidence' if c['track']=='retrieval' else 'analyze_text'
                        if tool not in available:raise RuntimeError('Tool unavailable: '+tool)
                        inputs={'claim':c['input'],'max_results':5} if c['track']=='retrieval' else {'text':c['input']}
                        start=time.perf_counter(); ts=utc()
                        try:
                            async with asyncio.timeout(args.case_timeout):
                                response=await session.call_tool(tool,arguments=inputs)
                            value=response.model_dump(mode='json',by_alias=True)
                            state='error' if value.get('isError') else 'completed'
                        except TimeoutError:
                            value={'error':'case timeout'};state='timeout'
                        except Exception as exc:
                            value={'error_type':type(exc).__name__};state='error'
                        # Some APIs express refusal as text even on a successful HTTP call.
                        rawtext=json.dumps(value,ensure_ascii=False).lower()
                        if any(x in rawtext for x in ['quota exceeded','quota limit reached','rate limit exceeded','too many requests','usage limit reached','the perseval backend is unavailable']):
                            state='quota' if 'backend is unavailable' not in rawtext else 'error'
                        manifest['records'].append({'case_id':c['id'],'tool':tool,'status':state,'input_sha256':digest(inputs),'start_at':ts,
                            'latency_ms':round((time.perf_counter()-start)*1000,3),'raw_response_sha256':digest(value),'raw_response':value})
                        save(args.output,manifest)
                        if state!='completed': raise RuntimeError('Stopped on first unsuccessful response: '+state)
                        if c is not selected[-1]:await asyncio.sleep(2)
        manifest['status']='CAPTURE_COMPLETE_UNREVIEWED'
    except Exception as exc:
        manifest['status']='CAPTURE_STOPPED';manifest['stop_reason_type']=type(exc).__name__
        # Do not log sensitive transport details or invent results.
        raise
    finally:
        manifest['finished_at']=utc();save(args.output,manifest)
def main():
    p=argparse.ArgumentParser()
    p.add_argument('--corpus',type=Path,default=ROOT/'corpus.seed.json');p.add_argument('--output',type=Path,required=True)
    p.add_argument('--execute-live',action='store_true');p.add_argument('--max-cases',type=int,required=True);p.add_argument('--offset',type=int,default=0)
    p.add_argument('--case-timeout',type=int,default=90);p.add_argument('--session-timeout',type=int,default=600)
    p.add_argument('--service-revision',default='UNKNOWN')
    a=p.parse_args()
    if not a.execute_live or not 1<=a.max_cases<=5 or a.offset<0 or min(a.case_timeout,a.session_timeout)<=0:
        p.error('Explicit --execute-live, 1..5 sequential calls, nonnegative offset and positive timeouts required. Respect the shared quota.')
    if not a.output.is_absolute():p.error('Use absolute private output path outside repository')
    if a.output.resolve().is_relative_to(ROOT.parents[1]):p.error('Output must remain outside repository')
    asyncio.run(run(a))
if __name__=='__main__':main()
