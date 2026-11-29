"""Read-only IBM Quantum verification. Credentials never enter returned evidence."""
from datetime import datetime, timezone
import requests
import re

JOB_ID = 'dboa3nk4148s73926edg'
BASES = {'us-east': 'https://quantum.cloud.ibm.com/api/v1',
         'eu-de': 'https://eu-de.quantum.cloud.ibm.com/api/v1'}


class QuantumConnectionError(ValueError):
    pass


def configuration_ready(cfg):
    key=cfg.get('api_key','');crn=cfg.get('instance_crn','');region=cfg.get('region','us-east')
    return (isinstance(key,str) and len(key)>20 and 'PEGA_AQUI' not in key
        and isinstance(crn,str) and region in BASES
        and bool(re.fullmatch(r'crn:v1:bluemix:public:quantum-computing:'+re.escape(region)+r':a/[A-Za-z0-9-]+:[A-Za-z0-9-]+::',crn)))


def verify_job(api_key, instance_crn, region='us-east', transport=None):
    """Only authenticate and GET the project's existing job; never submit QPU work."""
    if not configuration_ready({'api_key':api_key,'instance_crn':instance_crn,'region':region}):
        raise QuantumConnectionError('Falta configurar el acceso de lectura a IBM Quantum.')
    client = transport or requests
    try:
        response = client.post('https://iam.cloud.ibm.com/identity/token',
            data={'grant_type': 'urn:ibm:params:oauth:grant-type:apikey', 'apikey': api_key},
            headers={'Accept': 'application/json'}, timeout=(5, 15), allow_redirects=False)
        if response.status_code != 200:
            raise QuantumConnectionError('IBM no autorizó la conexión. Revisa la clave y sus permisos en el servidor.')
        token = response.json().get('access_token')
        if not isinstance(token, str) or not token:
            raise QuantumConnectionError('IBM no devolvió una autorización válida.')
        response = client.get(f'{BASES[region]}/jobs/{JOB_ID}', params={'exclude_params': 'true'},
            headers={'Accept': 'application/json', 'Authorization': f'Bearer {token}',
                     'Service-CRN': instance_crn, 'IBM-API-Version': '2024-01-01'},
            timeout=(5, 15), allow_redirects=False)
        if response.status_code != 200:
            raise QuantumConnectionError(f'No se pudo consultar el experimento (HTTP {response.status_code}). Revisa región, instancia y permiso de lectura.')
        job = response.json()
        status = job.get('state', {}).get('status') or job.get('status')
        allowed = {'Completed', 'Queued', 'Running', 'Failed', 'Cancelled', 'Creating', 'Validating', 'Pending'}
        if job.get('id') != JOB_ID or job.get('backend') != 'ibm_fez' or status not in allowed:
            raise QuantumConnectionError('La respuesta no coincide con el experimento registrado.')
        return {'connection': 'verified_live', 'job': JOB_ID, 'backend': 'ibm_fez',
                'status': status, 'checked_utc': datetime.now(timezone.utc).isoformat(),
                'operation': 'GET existing job details; no new QPU job',
                'counts_source': 'archived results, not refreshed by this check'}
    except QuantumConnectionError:
        raise
    except (requests.RequestException, ValueError, TypeError, AttributeError, KeyError):
        raise QuantumConnectionError('IBM Quantum no respondió de forma válida. Intenta más tarde; el archivo histórico sigue disponible.') from None

