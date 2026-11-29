"""Plain-language demo and an explicitly self-reported comprehension receipt."""
from datetime import datetime, timezone

ANSWERS = ('Pedir al responsable que confirme el uso y preparar una prueba aislada',
           'Se revisó un ejemplo ficticio y hace falta confirmar el uso real')


def comprehension_receipt(answer_action, answer_meaning, elapsed_seconds, ease):
    return {'type': 'self_reported_usability_check', 'version': '1.1.0',
        'recorded_utc': datetime.now(timezone.utc).isoformat(), 'scenario': 'synthetic Ubuntu capability review',
        'correct_answers': int(answer_action == ANSWERS[0]) + int(answer_meaning == ANSWERS[1]),
        'questions': 2, 'elapsed_seconds': round(max(0, float(elapsed_seconds)), 1),
        'ease_1_to_5': max(1, min(5, int(ease))),
        'pdf_generated': True, 'participant_identity_collected': False,
        'answers': [answer_action, answer_meaning],
        'limitations': 'Autoinforme de esta sesión. No prueba identidad, descarga efectiva, satisfacción de otros usuarios ni validación independiente.'}

