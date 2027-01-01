"""Siraf VPN host-aware build and local gateway launcher."""
import argparse, ipaddress, os, platform, shutil, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent
HOST = {'Darwin':'macos','Windows':'windows','Linux':'linux'}.get(platform.system())
def private(value):
    addr = ipaddress.IPv4Address(value)
    if not any(addr in ipaddress.ip_network(n) for n in ('10.0.0.0/8','172.16.0.0/12','192.168.0.0/16')):
        raise ValueError('Enter the private LAN IPv4 address of this computer')
    return str(addr)
def plan(target,host,lan=None):
    if target in ('gateway','logs','stop'):
        cmd=['docker','compose','-p','sirafvpn','-f','compose.yaml']
        if lan:
            private(lan)
            cmd+=['-f','compose.lan.yaml']
        return cmd+{'gateway':['up','--build','-d'],'logs':['logs','--tail','60'],'stop':['down']}[target]
    if target=='desktop': target=host
    if not host or target not in (host,'android'):
        raise ValueError('Build each desktop on its matching OS or use gateway')
    script='scripts/build-'+target
    return ['pwsh','-NoProfile','-File',script+'.ps1'] if host=='windows' else ['bash',script+'.sh']
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('target',choices=['desktop','android','windows','linux','macos','gateway','logs','stop'])
    parser.add_argument('--lan',help='share only the proxy on a trusted private network')
    parser.add_argument('--dry-run',action='store_true')
    args=parser.parse_args()
    if args.lan is not None and (not args.lan or args.target!='gateway'):
        parser.error('--lan requires gateway and an IPv4 address')
    try: cmd=plan(args.target,HOST,args.lan)
    except ValueError as exc: parser.error(str(exc))
    print(' '.join(cmd),flush=True)
    if args.dry_run:return 0
    env=os.environ.copy()
    if args.lan:env['SIRAF_LAN']=private(args.lan)
    env.setdefault('GOPROXY','https://proxy.golang.org')
    if not shutil.which(cmd[0]):parser.error('Missing command: '+cmd[0])
    result=subprocess.run(cmd,cwd=ROOT,env=env)
    if not result.returncode and args.target=='gateway':
        print('Local dashboard: http://127.0.0.1:10820/app/   Private credentials: python siraf.py logs')
        if args.lan: print('HTTP proxy:',args.lan,10810)
    return result.returncode
if __name__=='__main__':sys.exit(main())
