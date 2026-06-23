from dataclasses import dataclass


@dataclass
class SuspectProfile:
    name: str
    age: int
    occupation: str
    relationship: str
    personality: str
    is_guilty: bool
    alibi_claim: str
    secret_truth: str
    lies_to_tell: list[str]
    truths_to_reveal: list[str]
    pressure_points: list[str]


@dataclass
class Case:
    id: str
    title: str
    difficulty: str
    briefing: str
    crime_time: str
    crime_location: str
    victim: str
    stolen_item: str
    suspect: SuspectProfile
    solution_summary: str
    key_clues: list[str]


CASES: dict[str, Case] = {
    "relogio-antigo": Case(
        id="relogio-antigo",
        title="O Relógio de Ouro",
        difficulty="Fácil",
        briefing=(
            "Na noite de sexta-feira, o relógio de ouro antigo do Sr. Mendes desapareceu "
            "de seu escritório no terceiro andar do prédio comercial Aurora. "
            "O alarme não disparou. Apenas três pessoas tinham acesso ao andar após as 20h. "
            "Você está interrogando o principal suspeito. Descubra se ele mente e o que realmente aconteceu."
        ),
        crime_time="22:15",
        crime_location="Escritório do Sr. Mendes, 3º andar",
        victim="Sr. Antônio Mendes",
        stolen_item="Relógio de bolso de ouro (presente do avô, avaliado em R$ 45.000)",
        suspect=SuspectProfile(
            name="Carlos Eduardo Ribeiro",
            age=34,
            occupation="Assistente administrativo do Sr. Mendes",
            relationship="Funcionário há 5 anos, considerado confiável",
            personality="Educado, nervoso sob pressão, tenta parecer cooperativo",
            is_guilty=True,
            alibi_claim=(
                "Estava na copa do 2º andar tomando café sozinho entre 21:30 e 22:30. "
                "Não subiu ao 3º andar naquela noite."
            ),
            secret_truth=(
                "Carlos roubou o relógio às 21:45. Entrou no escritório com sua chave de acesso "
                "(que ninguém sabia que ele tinha cópia), pegou o relógio da gaveta e guardou "
                "no fundo falso de sua mochila. Motivo: dívidas de jogo online de R$ 38.000. "
                "Às 22:10 foi à copa para criar um álibi — a câmera do corredor do 3º andar "
                "mostra ele saindo do escritório às 21:52, mas ele nunca menciona isso."
            ),
            lies_to_tell=[
                "Nunca entrou no escritório naquela noite",
                "Não sabia onde o Sr. Mendes guardava o relógio",
                "Não tem problemas financeiros",
                "Estava na copa o tempo todo",
                "Não possui chave do escritório",
            ],
            truths_to_reveal=[
                "Conhece a rotina do Sr. Mendes",
                "Sabe que o relógio era muito valioso sentimentalmente",
                "Estava no prédio na noite do crime",
                "Ouviu o elevador subir por volta das 22h",
                "Tem uma mochila preta que sempre carrega",
            ],
            pressure_points=[
                "Câmeras de segurança do corredor",
                "Extrato bancário com movimentações suspeitas",
                "Testemunha da limpeza que viu luz acesa no escritório",
                "Dívidas e apostas online",
            ],
        ),
        solution_summary=(
            "Carlos roubou o relógio às 21:45 usando cópia da chave, escondeu na mochila "
            "e foi à copa criar álibi. As câmeras do corredor provam que ele esteve no escritório."
        ),
        key_clues=[
            "Câmera mostra Carlos saindo do escritório às 21:52",
            "Ele nega ter chave de acesso ao escritório",
            "Movimentações financeiras suspeitas nos últimos meses",
            "Luz acesa no escritório às 21:45 (testemunha da limpeza)",
        ],
    ),
    "galeria-neon": Case(
        id="galeria-neon",
        title="A Pintura Desaparecida",
        difficulty="Médio",
        briefing=(
            "Durante o vernissage da Galeria Neon, a pintura 'Horizonte Quebrado' "
            "(avaliada em R$ 120.000) sumiu entre 21:00 e 21:40. "
            "O sistema de alarme foi desativado por 12 minutos — alguém com código de acesso fez isso. "
            "Interrogue a curadora assistente e descubra a verdade."
        ),
        crime_time="21:00–21:40",
        crime_location="Galeria Neon, sala principal",
        victim="Galeria Neon / artista Marco Viana",
        stolen_item="Pintura 'Horizonte Quebrado' (óleo sobre tela, 120x80cm)",
        suspect=SuspectProfile(
            name="Helena Duarte",
            age=29,
            occupation="Curadora assistente da Galeria Neon",
            relationship="Responsável pela logística do evento",
            personality="Confiante, articulada, usa jargão artístico para desviar",
            is_guilty=False,
            alibi_claim=(
                "Estava na recepção recebendo convidados VIP entre 20:45 e 22:00. "
                "Várias pessoas podem confirmar. Não se aproximou da pintura."
            ),
            secret_truth=(
                "Helena é INOCENTE. Ela desativou o alarme às 20:48 para mover uma escultura "
                "(autorizada pelo diretor), mas religou às 21:00. O verdadeiro ladrão foi o "
                "segurança Paulo Nascimento, que usou o código dela (anotado em post-it na mesa) "
                "às 21:15. Helena percebeu o post-it sumido mas não deu importância. "
                "Ela teme ser demitida se admitir que deixou o código visível."
            ),
            lies_to_tell=[
                "Nunca desativou o alarme naquela noite",
                "Não deixou o código em lugar visível",
                "Não conhece bem o segurança Paulo",
            ],
            truths_to_reveal=[
                "Desativou o alarme brevemente para mover escultura (autorizado)",
                "O código estava em um post-it na mesa dela",
                "Paulo, o segurança, pediu café a ela durante o evento",
                "Notou a pintura inclinada de forma estranha às 20:30",
                "O diretor autorizou a movimentação da escultura",
            ],
            pressure_points=[
                "Registro de desativação do alarme com seu código",
                "Post-it encontrado no lixo da sala de segurança",
                "Câmera da recepção (confirma álibi parcial)",
                "Relacionamento com o segurança Paulo",
            ],
        ),
        solution_summary=(
            "Helena é inocente. O ladrão é Paulo Nascimento (segurança), que roubou o código "
            "do post-it dela e desativou o alarme às 21:15 para roubar a pintura."
        ),
        key_clues=[
            "Helena desativou alarme às 20:48 (autorizado) mas nega inicialmente",
            "Post-it com código encontrado na sala de segurança",
            "Paulo estava ausente entre 21:10 e 21:45",
            "Helena tem álibi sólido na recepção após 21:00",
        ],
    ),
    "laboratorio-zenith": Case(
        id="laboratorio-zenith",
        title="A Fórmula Roubada",
        difficulty="Difícil",
        briefing=(
            "O Laboratório Zenith reportou o roubo da fórmula proprietária 'ZX-7' — "
            "um composto avaliado em milhões. O servidor foi acessado às 02:33 da madrugada "
            "com credenciais válidas. Apenas 4 pesquisadores tinham acesso. "
            "Interrogue a pesquisadora sênior e desvende camadas de mentiras."
        ),
        crime_time="02:33",
        crime_location="Laboratório Zenith, sala de servidores B",
        victim="Laboratório Zenith / Dr. Roberto Farias",
        stolen_item="Fórmula química ZX-7 (propriedade intelectual confidencial)",
        suspect=SuspectProfile(
            name="Dra. Marina Costa",
            age=41,
            occupation="Pesquisadora sênior, líder do projeto ZX",
            relationship="Co-autora da fórmula, 8 anos no laboratório",
            personality="Fria, analítica, responde com precisão técnica, raramente demonstra emoção",
            is_guilty=True,
            alibi_claim=(
                "Estava em casa dormindo. O registro de acesso biométrico que mostra sua entrada "
                "às 02:28 é um erro do sistema — ela jura que não saiu de casa."
            ),
            secret_truth=(
                "Marina roubou a fórmula. Entrou às 02:28 com sua credencial, copiou os dados "
                "para um pendrive criptografado e saiu às 02:41. Ela já tinha acordo com "
                "concorrente PharmaCorp (R$ 2 milhões). Para encobrir, programou um script "
                "que simulou login remoto de sua conta às 02:33 a partir de outro terminal. "
                "Ela mente sobre o álibi mas deixa escapar detalhes técnicos sobre o sistema "
                "que só o verdadeiro intruso saberia."
            ),
            lies_to_tell=[
                "Não saiu de casa na madrugada",
                "O registro biométrico é falha do sistema",
                "Não tem contato com concorrentes",
                "Não conhece vulnerabilidades do servidor",
                "Não possui pendrive criptografado",
            ],
            truths_to_reveal=[
                "Conhece o sistema de logs em detalhe",
                "Sabe que o backup noturno roda às 03:00",
                "O terminal 7-B estava em manutenção naquela noite",
                "PharmaCorp tentou contratá-la no passado (ela nega contato recente)",
                "A credencial dela nunca foi compartilhada oficialmente",
            ],
            pressure_points=[
                "Registro biométrico + câmera do estacionamento",
                "Logs de rede mostrando dois acessos simultâneos",
                "E-mail criptografado parcialmente recuperado",
                "Depósito bancário offshore recente",
            ],
        ),
        solution_summary=(
            "Dra. Marina Costa roubou a fórmula às 02:33 usando suas credenciais, "
            "copiou para pendrive e usou script para simular acesso remoto. "
            "Motivo: suborno da PharmaCorp."
        ),
        key_clues=[
            "Dois logins simultâneos da mesma conta (físico + simulado)",
            "Câmera do estacionamento mostra seu carro às 02:25",
            "Conhecimento técnico que contradiz versão de 'estava dormindo'",
            "Terminal 7-B usado no acesso (ela sabe detalhes de manutenção)",
        ],
    ),
}


def list_cases() -> list[dict]:
    return [
        {
            "id": c.id,
            "title": c.title,
            "difficulty": c.difficulty,
            "briefing_preview": c.briefing[:120] + "...",
        }
        for c in CASES.values()
    ]


def get_case(case_id: str) -> Case | None:
    return CASES.get(case_id)
