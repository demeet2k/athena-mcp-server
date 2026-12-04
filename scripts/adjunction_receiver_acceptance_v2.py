#!/usr/bin/env python3
"""ATHENA.CATEGORY.ADJUNCTION.RECEIVER.V2 — pure offline receiver checks.

Pass a *built wheel* for release evidence, or an explicit candidate site directory
for lower-grade local structural tests. These are never equivalent proof levels.
No network access, external writes, deployment, auth, tool effects, or LLM use.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

TARGET_TOOLS = frozenset({
    "athena_category_adjunction_forward", "athena_category_adjunction_right",
    "athena_category_adjunction_inverse", "athena_category_adjunction_certify",
})
RESOURCE = "athena://character/category-adjunction/v2"
CHILD = r'''
import json, sys
sys.path.insert(0, sys.argv[1])
from athena_mcp.server import Server
from athena_mcp import dispatch

server=Server(sys.argv[2])
def rpc(i,method,params=None):
    msg={'jsonrpc':'2.0','id':i,'method':method}
    if params is not None: msg['params']=params
    out=dispatch.handle(server,msg)
    if not out or 'error' in out: raise RuntimeError(f'RPC_ERROR {method} {out}')
    return out['result']
def tool(i,name,args=None):
    q=rpc(i,'tools/call',{'name':name,'arguments':args or {}})
    if q.get('isError') or 'structuredContent' not in q:
        raise RuntimeError(f'TOOL_ERROR {name} {q}')
    return q['structuredContent']

names=[x['name'] for x in rpc(1,'tools/list')['tools']]
resources=[x['uri'] for x in rpc(2,'resources/list')['resources']]
rs=rpc(3,'resources/read',{'uri':sys.argv[3]})
content=json.loads(rs['contents'][0]['text'])
fw=tool(4,'athena_category_adjunction_forward',{'traits':['humility']})
rw=tool(5,'athena_category_adjunction_right',{'allowed_actions':fw['action_image']})
inv=tool(6,'athena_category_adjunction_inverse',{'observed_actions':['correct']})
cert=tool(7,'athena_category_adjunction_certify')
manifest=tool(8,'athena_runtime_manifest')
bad=rpc(9,'tools/call',{'name':'athena_category_adjunction_forward','arguments':{'traits':['omniscience']}})
checks={
    'unique_tool_namespace':len(names)==len(set(names)),
    'four_read_only_tools':set(json.loads(sys.argv[4])).issubset(set(names)),
    'registered_v1_dependency':'athena_category_certify' in names,
    'v2_resource_in_list':sys.argv[3] in resources,
    'v2_resource_json_schema':content.get('authority')=='NONE' and content.get('automatic_activation') is False,
    'v2_manifest_organ':manifest.get('organs',{}).get('category_adjunction_v2',{}).get('effect_authority')=='NONE',
    'v1_manifest_unchanged':'category_inversion' in manifest.get('organs',{}),
    'certificate_scope':cert.get('status')=='DERIVED_EXACT_ADJUNCTION_WITH_FINITE_TESTS' and cert.get('ntraits')==9 and cert.get('nactions')==24,
    'certificate_pair_checks':cert.get('adjunction_pair_checks',0)>=20000,
    'forward_includes_correct':'correct' in fw.get('action_image',[]),
    'right_unit_counit':rw.get('interior_counit_preserved') is True and 'humility' in rw.get('maximal_safe_traits',[]),
    'ambiguous_inverse_exposed':inv.get('exact_fibre_count')==0 and inv.get('inclusion_minimal_cover_count')==2,
    'inverse_not_persona_attribution':inv.get('identity_inference') is False and inv.get('execution_authority')=='NONE',
    'bad_unknown_trait_fails_closed':bad.get('isError') is True,
    'no_effects_or_persona_autohook':rw.get('permission_granted') is False and manifest['organs']['category_adjunction_v2'].get('auto_activation') is False,
}
server.store.close()
print(json.dumps({'status':'PASS' if all(checks.values()) else 'FAIL',
                  'checks':checks,'passed':sum(checks.values()),'total':len(checks),
                  'execution_authority':'NONE','automatic_activation':False},sort_keys=True))
'''


def check(site: Path | None, wheel: Path | None, sha256: str | None) -> dict:
    if (site is None) == (wheel is None):
        raise ValueError('choose exactly one source: --site or --wheel')
    if site is not None:
        if sha256 is not None:
            raise ValueError('wheel SHA256 pin requires --wheel, not --site')
        if not (site / 'athena_mcp/__init__.py').is_file():
            raise ValueError('site directory lacks installable Athena package')
        digest = None
        source = 'CANDIDATE_INSTALLED_SITE_NOT_WHEEL'
    else:
        if wheel is None or not wheel.is_file() or wheel.suffix != '.whl':
            raise ValueError('wheel file not found')
        digest = hashlib.sha256(wheel.read_bytes()).hexdigest()
        if sha256 and digest != sha256.lower().removeprefix('sha256:'):
            raise ValueError('pinned wheel SHA256 mismatch')
        source = 'OFFLINE_WHEEL_CONSUMER'
    with tempfile.TemporaryDirectory(prefix='athena-adjunction-receiver-') as tmp:
        root = Path(tmp)
        if wheel is not None:
            dest = root / 'site'
            p = subprocess.run([sys.executable,'-m','pip','install','--no-index',
                                '--no-deps','--disable-pip-version-check',
                                '--target',str(dest),str(wheel)],
                                cwd=root,capture_output=True,text=True,timeout=120,
                                env={**os.environ,'PIP_NO_INDEX':'1'})
            if p.returncode:
                raise RuntimeError(f'offline installation failure: {p.stderr[-1200:]}')
        else:
            dest = site
        proc = subprocess.run([sys.executable,'-I','-c',CHILD,str(dest),
                               str(root / 'state.sqlite'),RESOURCE,
                               json.dumps(sorted(TARGET_TOOLS))],cwd=root,
                               capture_output=True,text=True,timeout=60,
                               env={**os.environ,'PYTHONNOUSERSITE':'1'})
        if proc.returncode:
            raise RuntimeError(f'isolated receiver failed: {proc.stderr[-1200:]}')
        consumer = json.loads(proc.stdout)
    return {
        'artifact':'ATHENA.CATEGORY.ADJUNCTION.RECEIVER.V2',
        'status':consumer['status'],
        'scope':source,'wheel_sha256':'sha256:'+digest if digest else None,
        'consumer':consumer,'no_external_actions':True,
        'not_proved':['GitHub release qualifier','production deployment',
                      'same source as future master','model weights or psychology',
                      'broad throughput gain'],
    }


def main() -> int:
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--site',type=Path)
    ap.add_argument('--wheel',type=Path)
    ap.add_argument('--sha256')
    ap.add_argument('--output',type=Path)
    args=ap.parse_args()
    try:
        receipt=check(args.site,args.wheel,args.sha256)
        if args.output:
            args.output.parent.mkdir(parents=True,exist_ok=True)
            args.output.write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
        print(json.dumps(receipt,indent=2,sort_keys=True))
        return 0 if receipt['status']=='PASS' else 1
    except (OSError,ValueError,RuntimeError,subprocess.TimeoutExpired) as e:
        print(json.dumps({'status':'HOLD','error':str(e)[:1000],
                          'artifact':'ATHENA.CATEGORY.ADJUNCTION.RECEIVER.V2'}),file=sys.stderr)
        return 2

if __name__=='__main__':
    raise SystemExit(main())
