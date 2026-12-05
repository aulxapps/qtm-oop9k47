#!/usr/bin/env python3
"""Read-only Oopsy release-evidence evaluator. Never publishes, deploys or changes gates."""
from __future__ import annotations
import argparse,json,re
from pathlib import Path
SHA=re.compile(r'^[0-9a-f]{40}$')
def evaluate(e):
    blockers=[]
    def require(condition,message):
        if not condition:blockers.append(message)
    repo=e.get('repository',{});art=e.get('artwork',{});games=e.get('games',{});tests=e.get('tests',{});voice=e.get('audio',{});privacy=e.get('privacy',{})
    local=repo.get('local_sha','');remote=repo.get('remote_sha','')
    require(bool(SHA.fullmatch(local)) and local==remote,'Full local and remote commit SHA must match.')
    require(repo.get('private') is True,'Private repository status must be verified.')
    require(repo.get('clean_worktree') is True,'Clean worktree must be verified.')
    require(games.get('original_count')==26 and games.get('premium_count')==63,'Approved catalogue counts must be preserved (26 original + 63 premium).')
    require(games.get('route_regression_passed') is True,'Catalogue route regression has not passed.')
    require(games.get('complete_premium_art')==63,'Not all 63 premium games have all required artwork.')
    vals=[art.get(k) for k in ('total','missing','candidate','approved')]
    counts_valid=all(isinstance(v,int) and not isinstance(v,bool) and v>=0 for v in vals)
    require(counts_valid and sum(vals[1:])==vals[0] and vals[0]>0,'Artwork ledger counts must be present and add up.')
    require(art.get('missing')==0,'Missing artwork remains.')
    require(art.get('candidate')==0,'Unapproved candidate artwork remains.')
    require(art.get('owner_review_complete') is True,'Owner artwork approval has not been recorded.')
    require(art.get('approved_hashes_preserved') is True,'Approved artwork hash preservation has not been verified.')
    require(art.get('visual_identity_passed') is True,'Game-specific visual identity check has not passed.')
    for kind in ('native_build','unit','ui'):
        result=tests.get(kind,{})
        require(result.get('status')=='passed' and result.get('sha')==local and bool(SHA.fullmatch(local)),f'{kind} has not passed on the exact current SHA.')
        require(bool(result.get('evidence')) and isinstance(result.get('evidence'),str),f'{kind} lacks recorded evidence.')
        if kind!='native_build':
            n=result.get('executed')
            require(isinstance(n,int) and not isinstance(n,bool) and n>0,f'{kind} has no positive executed test count.')
    require(voice.get('character_voice_approved') is True,'Final character voice has not been approved.')
    require(voice.get('teacher_voice_approved') is True,'Final teacher voice has not been approved.')
    require(voice.get('commercial_licences_reviewed') is True,'Commercial audio licence review is incomplete.')
    require(voice.get('offline_playback_tested') is True,'Offline playback has not been tested.')
    require(privacy.get('child_nickname_local_only_tested') is True,'Local-only child nickname privacy has not been tested.')
    require(privacy.get('parent_controls_tested') is True,'Parent controls have not been tested.')
    return {'release_ready':not blockers,'blockers':blockers,'note':'Evidence evaluator only; it never authorizes publication, payment, permission changes or bypassing owner review.'}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('evidence');p.add_argument('--report',required=True);a=p.parse_args()
    e=json.loads(Path(a.evidence).read_text());r=evaluate(e);Path(a.report).write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,indent=2));return int(not r['release_ready'])
if __name__=='__main__':raise SystemExit(main())
