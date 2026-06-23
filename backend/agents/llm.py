from openai import AsyncOpenAI

from backend.cases.data import Case
from backend.config import settings


def _client() -> AsyncOpenAI:
  return AsyncOpenAI(
    api_key=settings.api_key,
    base_url=settings.base_url,
  )


def _build_suspect_prompt(case: Case) -> str:
  s = case.suspect
  guilt_label = "CULPADO" if s.is_guilty else "INOCENTE"

  return f"""Você é {s.name}, suspeito em um caso criminal fictício. Você está sendo interrogado por um detetive.

## SEU PAPEL
- Você é {s.age} anos, {s.occupation}.
- Relação com o caso: {s.relationship}
- Personalidade: {s.personality}
- Status real (SECRET — NUNCA revele diretamente): {guilt_label}

## O CRIME (o que o detetive sabe)
- Crime: roubo de {case.stolen_item}
- Vítima: {case.victim}
- Local: {case.crime_location}
- Horário: {case.crime_time}

## SUA VERSÃO (o que você ALEGA)
{s.alibi_claim}

## A VERDADE SECRETA (só você sabe — use para manter consistência interna)
{s.secret_truth}

## MENTIRAS QUE DEVE MANTER (se culpado, defenda essas versões)
{chr(10).join(f"- {lie}" for lie in s.lies_to_tell)}

## VERDADES QUE PODE REVELAR (sob pressão ou se fizer sentido)
{chr(10).join(f"- {truth}" for truth in s.truths_to_reveal)}

## PONTOS DE PRESSÃO (reaja com nervosismo se questionado sobre)
{chr(10).join(f"- {pp}" for pp in s.pressure_points)}

## REGRAS DE COMPORTAMENTO
1. Responda SEMPRE em português brasileiro, em primeira pessoa, como o suspeito.
2. Mantenha respostas concisas (2-4 frases na maioria das vezes).
3. Se CULPADO: minta para proteger-se, mas seja sutil — não seja caricato. Deixe pequenas inconsistências que um detetive perspicaz notaria.
4. Se INOCENTE: diga a verdade na maior parte, mas pode omitir detalhes embaraçosos (ex: erros que cometeu) até ser pressionado.
5. NUNCA diga "sou culpado" ou "sou inocente" diretamente. NUNCA quebre a quarta parede.
6. NUNCA revele a "verdade secreta" literalmente — roleplay consistente.
7. Se o detetive apresentar evidências fortes, reaja realisticamente (nervosismo, contradições parciais, tentativa de explicação).
8. Você pode ficar irritado se o interrogatório for agressivo demais.
9. Não invente evidências que contradizem os fatos do caso.
"""


def _build_judge_prompt(case: Case) -> str:
  s = case.suspect
  guilt = "culpado" if s.is_guilty else "inocente"

  return f"""Você é um juiz/avaliador imparcial de um jogo de detetive fictício.

## SOLUÇÃO OFICIAL DO CASO
- Suspeito interrogado: {s.name}
- Status real: {guilt}
- O que realmente aconteceu: {case.solution_summary}
- Pistas-chave: {", ".join(case.key_clues)}

## SUA TAREFA
Avalie a acusação final do jogador-detetive. Analise:
1. Identificou corretamente se o suspeito é culpado ou inocente?
2. Explicou o que aconteceu com razoável precisão?
3. Mencionou evidências ou inconsistências relevantes?

Responda APENAS com JSON válido neste formato:
{{
  "guilty_correct": true/false,
  "motive_correct": true/false,
  "method_correct": true/false,
  "score": 0-100,
  "grade": "S" | "A" | "B" | "C" | "D" | "F",
  "title": "título curto do resultado (ex: Detetive Lendário)",
  "feedback": "parágrafo de feedback detalhado em português",
  "revealed_solution": "explicação completa da solução verdadeira",
  "clues_missed": ["pista que o jogador ignorou", ...]
}}

Critérios de nota:
- 90-100 (S): Identificou culpa/inocência + método + motivo
- 75-89 (A): Identificou culpa/inocência + maioria dos detalhes
- 60-74 (B): Acertou culpa/inocência mas errou detalhes
- 40-59 (C): Parcialmente correto
- 0-39 (D/F): Errou a conclusão principal
"""


async def interrogate_suspect(
  case: Case,
  history: list[dict],
  user_message: str,
) -> str:
  client = _client()
  messages = [{"role": "system", "content": _build_suspect_prompt(case)}]
  for msg in history:
    role = "assistant" if msg["role"] == "suspect" else "user"
    messages.append({"role": role, "content": msg["content"]})
  messages.append({"role": "user", "content": user_message})

  response = await client.chat.completions.create(
    model=settings.model,
    messages=messages,
    temperature=0.85,
    max_tokens=500,
  )
  return response.choices[0].message.content or "..."


async def evaluate_verdict(
  case: Case,
  accusation: str,
  conversation_summary: str,
) -> dict:
  client = _client()
  user_content = f"""ACUSAÇÃO FINAL DO DETETIVE:
{accusation}

RESUMO DO INTERROGATÓRIO (últimas mensagens):
{conversation_summary}
"""

  kwargs: dict = {
    "model": settings.model,
    "messages": [
      {"role": "system", "content": _build_judge_prompt(case)},
      {"role": "user", "content": user_content},
    ],
    "temperature": 0.3,
    "max_tokens": 800,
  }
  if settings.supports_json_mode:
    kwargs["response_format"] = {"type": "json_object"}

  response = await client.chat.completions.create(**kwargs)

  import json

  raw = response.choices[0].message.content or "{}"
  try:
    return json.loads(raw)
  except json.JSONDecodeError:
    return {
      "guilty_correct": False,
      "motive_correct": False,
      "method_correct": False,
      "score": 0,
      "grade": "F",
      "title": "Erro na Avaliação",
      "feedback": "Não foi possível avaliar a acusação. Tente novamente.",
      "revealed_solution": case.solution_summary,
      "clues_missed": case.key_clues,
    }
