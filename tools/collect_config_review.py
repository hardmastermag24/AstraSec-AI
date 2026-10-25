"""Supplemental local review: installed packages and effective SSH client policy only."""
import datetime,hashlib,json,os,re,subprocess
from pathlib import Path

def run(args):
 try:
  p=subprocess.run(args,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15,env={'PATH':'/usr/sbin:/usr/bin:/sbin:/bin','LC_ALL':'C'})
  return p.stdout.decode(errors='replace'),p.returncode
 except (OSError,subprocess.TimeoutExpired):return '',-1

def collect():
 records=[]
 text,status=run(['dpkg-query','-W','-f=${binary:Package}\t${Version}\t${db:Status-Status}\n'])
 packages=[line for line in text.splitlines() if re.match(r'^(openssl|libssl[^\t]*|gnupg|liboqs[^\t]*|openssh-client|openssh-server)\t',line) and line.endswith('\tinstalled')]
 records.append({'kind':'installed_packages','exit_code':status,'lines':packages,'limitation':'Only installed package records; no conclusion about other installation methods.'})
 text,status=run(['ssh','-G','-F','/etc/ssh/ssh_config','localhost'])
 allowed={'ciphers','macs','kexalgorithms','hostkeyalgorithms','pubkeyacceptedalgorithms'}
 lines=[line for line in text.splitlines() if line.split(' ',1)[0] in allowed]
 records.append({'kind':'system_ssh_client_policy_localhost','exit_code':status,'lines':lines,'limitation':'Offline effective system SSH client policy for localhost only. No network connection, no user SSH config, no server negotiation.'})
 text,status=run(['systemctl','is-active','ssh.service'])
 records.append({'kind':'ssh_server_service_state','exit_code':status,'lines':text.splitlines(),'limitation':'Service state alone does not establish algorithms or active sessions.'})
 now=datetime.datetime.now(datetime.timezone.utc).isoformat()
 body=json.dumps({'schema':'astrasec-config-review-v1','capture_utc':now,'records':records,'external_services_used':False},ensure_ascii=False,indent=2).encode()
 folder=Path.home()/'evidencias-astrasec'/('config_'+datetime.datetime.now(datetime.timezone.utc).strftime('%Y%m%dT%H%M%SZ'));folder.mkdir(parents=True,mode=0o700)
 output=folder/'config_review.json';output.write_bytes(body);output.chmod(0o600)
 print(body.decode());print('Archivo:',output);print('SHA-256:',hashlib.sha256(body).hexdigest())

if __name__=='__main__':collect()
