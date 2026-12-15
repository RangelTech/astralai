"""Textos fixos dos relatórios pagos (numerologia, mapa, ano 2027, casal).

A IA escreve só a carta pessoal; tudo o que está aqui entra no PDF mesmo se a IA estiver fora do ar.
"""

NUM = {
    1: {"arquetipo": "O Pioneiro", "chave": "começo, coragem, liderança",
        "luz": ["Toma a frente quando todo mundo trava", "Cria caminho onde não existe", "Decide rápido e banca a decisão"],
        "sombra": ["Impaciência com o ritmo dos outros", "Dificuldade de pedir ajuda", "Orgulho que fecha portas"],
        "amor": "Ama com intensidade e gosta de conquistar. Precisa de alguém que admire sua independência sem competir com ela.",
        "trabalho": "Rende mais à frente de algo: negócio próprio, cargo de decisão, projeto que começa do zero.",
        "conselho": "Comece o que está adiando. A sua força aparece no primeiro passo, não no planejamento eterno.",
        "cor": "vermelho e dourado", "dia": "domingo"},
    2: {"arquetipo": "O Diplomata", "chave": "parceria, sensibilidade, paciência",
        "luz": ["Percebe o que ninguém falou", "Une pessoas e acalma conflitos", "Cuida dos detalhes que fazem diferença"],
        "sombra": ["Engolir o que sente para evitar briga", "Depender da aprovação dos outros", "Indecisão quando precisa escolher"],
        "amor": "Nasceu para a vida a dois. Dá muito e precisa aprender a pedir na mesma medida.",
        "trabalho": "Brilha em sociedade, atendimento, negociação, saúde, qualquer lugar onde escutar é o diferencial.",
        "conselho": "Sua opinião vale tanto quanto a dos outros. Fale antes de acumular.",
        "cor": "prata e branco", "dia": "segunda-feira"},
    3: {"arquetipo": "O Comunicador", "chave": "expressão, alegria, criatividade",
        "luz": ["Conquista pela palavra e pelo carisma", "Transforma o comum em algo bonito", "Leva leveza para lugares pesados"],
        "sombra": ["Começar muita coisa e terminar pouca", "Esconder tristeza atrás do humor", "Gastar energia (e dinheiro) com dispersão"],
        "amor": "Precisa de admiração e de conversa. Relação sem riso e sem novidade apaga a sua chama.",
        "trabalho": "Comunicação, vendas, arte, ensino, redes sociais: onde a sua voz é o produto.",
        "conselho": "Escolha uma ideia e leve até o fim. O talento você já tem; falta a constância.",
        "cor": "amarelo e laranja", "dia": "quinta-feira"},
    4: {"arquetipo": "O Construtor", "chave": "trabalho, método, segurança",
        "luz": ["Faz acontecer com disciplina", "É a pessoa em quem todo mundo confia", "Constrói patrimônio tijolo por tijolo"],
        "sombra": ["Rigidez com mudanças", "Trabalhar demais e viver de menos", "Cobrar dos outros o próprio padrão"],
        "amor": "Ama com atos: presença, lealdade, contas em dia. Precisa aprender a dizer o que sente em palavras.",
        "trabalho": "Gestão, finanças, engenharia, qualquer área que pede processo e entrega no prazo.",
        "conselho": "Segurança não vem só de controle. Abra espaço para o imprevisto bom entrar.",
        "cor": "verde e marrom", "dia": "sábado"},
    5: {"arquetipo": "O Aventureiro", "chave": "liberdade, mudança, movimento",
        "luz": ["Se adapta a qualquer situação", "Curiosidade que abre portas", "Coragem para recomeçar quantas vezes for preciso"],
        "sombra": ["Tédio fácil e fuga da rotina", "Excesso: comida, gasto, prazer", "Dificuldade de assumir compromisso longo"],
        "amor": "Precisa de parceria que seja também aventura. Prisão emocional faz você ir embora, mesmo amando.",
        "trabalho": "Vendas, viagem, marketing, empreender, trabalho que muda todo dia.",
        "conselho": "Liberdade de verdade vem de escolha consciente, não de fugir. Fique onde vale a pena.",
        "cor": "azul-turquesa", "dia": "quarta-feira"},
    6: {"arquetipo": "O Guardião", "chave": "amor, família, responsabilidade",
        "luz": ["Cuida de todos ao redor", "Cria lar e acolhimento onde passa", "Senso de justiça e beleza"],
        "sombra": ["Carregar problema que não é seu", "Perfeccionismo com quem ama", "Se esquecer de si para servir"],
        "amor": "Leal e romântico, ama para a vida toda. Cuidado para não virar pai ou mãe do parceiro.",
        "trabalho": "Saúde, educação, beleza, gastronomia, decoração, terapia: cuidar é o seu ofício.",
        "conselho": "Cuidar de você não é egoísmo. Ninguém dá o que não tem.",
        "cor": "rosa e azul-claro", "dia": "sexta-feira"},
    7: {"arquetipo": "O Sábio", "chave": "busca, intuição, profundidade",
        "luz": ["Intuição que acerta antes da prova", "Mente analítica e estudiosa", "Fé e conexão com o invisível"],
        "sombra": ["Isolamento e desconfiança", "Pensar demais e agir de menos", "Dificuldade de mostrar emoção"],
        "amor": "Precisa de alguém que respeite o seu silêncio e converse sobre o que importa de verdade.",
        "trabalho": "Pesquisa, tecnologia, espiritualidade, análise, ensino: onde profundidade vale mais que pressa.",
        "conselho": "Confie no que você já sabe por dentro. A resposta que procura fora já está aí.",
        "cor": "violeta e roxo", "dia": "segunda-feira"},
    8: {"arquetipo": "O Realizador", "chave": "poder, prosperidade, ambição",
        "luz": ["Visão de negócio e de dinheiro", "Força para comandar e entregar resultado", "Resiliência: cai e volta maior"],
        "sombra": ["Medir valor pelo que tem", "Controle e autoritarismo", "Trabalho que engole a vida pessoal"],
        "amor": "Ama protegendo e provendo. Precisa de parceria forte, que caminhe junto e não atrás.",
        "trabalho": "Empreender, liderar, investir, direito, gestão de grandes resultados.",
        "conselho": "Dinheiro é ferramenta, não medida de valor. Prospere sem pagar com a paz.",
        "cor": "preto e dourado", "dia": "sábado"},
    9: {"arquetipo": "O Humanitário", "chave": "compaixão, encerramento, sabedoria",
        "luz": ["Generosidade enorme", "Enxerga o todo e perdoa", "Inspira pela própria história"],
        "sombra": ["Dificuldade de deixar ir", "Se doar até se esvaziar", "Idealizar pessoas e se frustrar"],
        "amor": "Ama de forma madura e entregue. Precisa fechar ciclos antigos para o novo amor caber.",
        "trabalho": "Causas, arte, saúde, espiritualidade, ensino: trabalho com propósito maior que o salário.",
        "conselho": "Encerrar também é amor. Solte o que já cumpriu o papel na sua vida.",
        "cor": "vinho e dourado", "dia": "terça-feira"},
    11: {"arquetipo": "O Mensageiro (número mestre)", "chave": "intuição, inspiração, missão",
         "luz": ["Intuição quase profética", "Inspira multidões pelo exemplo", "Sensibilidade espiritual rara"],
         "sombra": ["Ansiedade e nervos à flor da pele", "Sentir demais o ambiente", "Duvidar do próprio dom"],
         "amor": "Busca conexão de alma. Relação superficial cansa você em semanas.",
         "trabalho": "Ensinar, aconselhar, curar, criar: o seu trabalho mexe com as pessoas por dentro.",
         "conselho": "O que você sente tem fundamento. Proteja sua energia e assuma o seu dom.",
         "cor": "prata e lilás", "dia": "segunda-feira"},
    22: {"arquetipo": "O Mestre Construtor (número mestre)", "chave": "visão, obra, legado",
         "luz": ["Transforma sonho grande em realidade", "Une visão e execução", "Constrói coisas que ficam"],
         "sombra": ["Pressão interna enorme", "Medo de não estar à altura", "Controle excessivo"],
         "amor": "Quer construir uma vida sólida a dois. Precisa de alguém que acredite no projeto junto.",
         "trabalho": "Grandes projetos, empresas, obras, instituições: o seu tamanho é grande.",
         "conselho": "Um tijolo por dia. A obra é grande, mas se faz no passo do hoje.",
         "cor": "verde-escuro e dourado", "dia": "sábado"},
    33: {"arquetipo": "O Mestre do Amor (número mestre)", "chave": "cura, serviço, ensinamento",
         "luz": ["Amor que cura quem está perto", "Ensina pelo exemplo", "Paciência e compaixão profundas"],
         "sombra": ["Sacrifício em excesso", "Culpa por não salvar todos", "Esquecer as próprias necessidades"],
         "amor": "Ama de forma incondicional. Precisa escolher alguém que devolva cuidado.",
         "trabalho": "Cura, educação, causas sociais, espiritualidade.",
         "conselho": "Você não precisa carregar o mundo. Servir começa por si.",
         "cor": "azul-celeste e branco", "dia": "sexta-feira"},
}

POSICAO = {
    "destino": ("Número de Destino", "a estrada da sua vida", "Calculado pela data de nascimento completa. Mostra a missão, o tipo de experiência que a vida vai trazer e o que você veio aprender."),
    "expressao": ("Número de Expressão", "os seus talentos", "Calculado por todas as letras do nome. Mostra como você age no mundo e os dons que já nasceram prontos."),
    "alma": ("Número da Alma", "o que o seu coração quer", "Calculado pelas vogais do nome. Mostra o desejo mais íntimo, aquilo que faz você se sentir em casa."),
    "personalidade": ("Número da Personalidade", "como os outros te veem", "Calculado pelas consoantes do nome. Mostra a primeira impressão que você causa."),
}

ANO = {
    1: ("Ano de começo", "Plantar. Abrir negócio, mudar de emprego, iniciar relação, projeto novo: o que nascer agora dura nove anos.", "Não esperar o momento perfeito. Quem hesita em ano 1 atrasa o ciclo inteiro."),
    2: ("Ano de parceria e paciência", "Crescer por dentro e em dupla. Sociedades, casamento, reconciliação, detalhes que amadurecem o que começou.", "Ansiedade. As coisas andam devagar e isso é parte do plano."),
    3: ("Ano de expressão e alegria", "Aparecer. Comunicação, vendas, criatividade, viagens curtas, vida social e romance leve.", "Gastar demais e espalhar energia em mil frentes."),
    4: ("Ano de trabalho e base", "Construir. Organizar finanças, saúde, casa e carreira. Esforço de agora vira segurança depois.", "Cansaço e rigidez. Programe descanso como compromisso."),
    5: ("Ano de mudança e liberdade", "Mudar. Viagens, casa nova, emprego novo, reinvenção. Portas se abrem rápido.", "Decisões por impulso e excessos."),
    6: ("Ano do amor e da família", "Cuidar. Casamento, filhos, casa, reconciliações e compromissos sérios.", "Assumir responsabilidade que é dos outros."),
    7: ("Ano de introspecção", "Aprofundar. Estudo, terapia, espiritualidade, planejamento. Menos barulho, mais clareza.", "Isolamento e desconfiança. Não confunda pausa com fracasso."),
    8: ("Ano de colheita e dinheiro", "Realizar. Promoções, negócios, investimentos e reconhecimento pelo que foi construído.", "Ganância e brigas por poder. Prosperidade pede ética."),
    9: ("Ano de encerramento", "Fechar ciclos. Terminar o que ficou pela metade, desapegar, perdoar, limpar espaço para o novo.", "Começar algo grande agora. Prepare, mas lance no próximo ano."),
}
ANO[11], ANO[22], ANO[33] = ANO[2], ANO[4], ANO[6]

MESES = ["Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]

MES_PESSOAL = {
    1: "Mês de iniciativa: lance, proponha, comece.",
    2: "Mês de paciência e parcerias: escute mais, negocie, espere a resposta.",
    3: "Mês social e criativo: apareça, divulgue, encontre pessoas.",
    4: "Mês de trabalho pesado: organize contas, rotina e saúde.",
    5: "Mês de movimento: mudanças, viagens e novidades chegam rápido.",
    6: "Mês da família e do amor: casa, relacionamento e cuidado.",
    7: "Mês de recolhimento: estude, descanse, revise planos.",
    8: "Mês de dinheiro e resultado: cobre, venda, negocie aumento.",
    9: "Mês de limpeza: encerre pendências e desapegue.",
}

SIGNO = {
    "Áries": {"essencia": "coragem, impulso e vontade de vencer", "estilo": "de forma direta, rápida e apaixonada", "sombra": "impaciência e pavio curto"},
    "Touro": {"essencia": "estabilidade, prazer e persistência", "estilo": "com calma, lealdade e os pés no chão", "sombra": "teimosia e apego"},
    "Gêmeos": {"essencia": "curiosidade, conversa e agilidade mental", "estilo": "com palavras, humor e muita troca de ideias", "sombra": "dispersão e inconstância"},
    "Câncer": {"essencia": "afeto, memória e proteção", "estilo": "com cuidado, intuição e necessidade de segurança emocional", "sombra": "melindre e apego ao passado"},
    "Leão": {"essencia": "brilho, generosidade e criatividade", "estilo": "de forma calorosa, intensa e com orgulho", "sombra": "vaidade e necessidade de aplauso"},
    "Virgem": {"essencia": "análise, serviço e aperfeiçoamento", "estilo": "com atenção aos detalhes e gestos práticos", "sombra": "autocrítica e preocupação"},
    "Libra": {"essencia": "harmonia, beleza e parceria", "estilo": "com charme, diplomacia e senso de justiça", "sombra": "indecisão e medo de desagradar"},
    "Escorpião": {"essencia": "intensidade, mistério e transformação", "estilo": "de forma profunda, magnética e tudo-ou-nada", "sombra": "ciúme e controle"},
    "Sagitário": {"essencia": "liberdade, fé e expansão", "estilo": "com otimismo, franqueza e sede de aventura", "sombra": "exagero e promessas demais"},
    "Capricórnio": {"essencia": "ambição, disciplina e responsabilidade", "estilo": "com seriedade, estratégia e paciência", "sombra": "frieza e excesso de cobrança"},
    "Aquário": {"essencia": "originalidade, amizade e visão de futuro", "estilo": "de um jeito único, livre e pouco convencional", "sombra": "distanciamento emocional"},
    "Peixes": {"essencia": "sensibilidade, imaginação e compaixão", "estilo": "com empatia, romantismo e intuição", "sombra": "fuga da realidade e falta de limites"},
}

PLANETA = {
    "Sol": ("a sua essência", "Quem você é no centro, o que te dá energia e orgulho."),
    "Lua": ("as suas emoções", "Como você sente, do que precisa para se sentir segura(o) e como reage quando o mundo aperta."),
    "Mercúrio": ("a sua mente", "Como você pensa, aprende, fala e toma decisões."),
    "Vênus": ("o seu jeito de amar", "O que você acha bonito, como se apaixona e o que valoriza numa relação."),
    "Marte": ("a sua força", "Como você briga pelo que quer, a sua energia sexual e o seu modo de agir."),
    "Júpiter": ("a sua sorte", "Onde a vida se expande para você e de onde vem a abundância."),
    "Saturno": ("as suas lições", "Onde a vida cobra disciplina e onde, com tempo, você vira referência."),
    "Urano": ("a sua revolução", "Onde você quebra padrões (planeta de geração)."),
    "Netuno": ("os seus sonhos", "Onde mora a inspiração e a espiritualidade (planeta de geração)."),
    "Plutão": ("a sua transformação", "Onde você morre e renasce mais forte (planeta de geração)."),
}

CASA = {
    1: "identidade e aparência", 2: "dinheiro e valores", 3: "comunicação e irmãos", 4: "lar e família",
    5: "amor, prazer e criatividade", 6: "trabalho diário e saúde", 7: "casamento e parcerias", 8: "intimidade, crises e heranças",
    9: "estudos, viagens e fé", 10: "carreira e reputação", 11: "amigos e projetos", 12: "espiritualidade e o inconsciente",
}

ELEM_TXT = {
    "fogo": "Fogo: entusiasmo, coragem e ação.",
    "terra": "Terra: praticidade, constância e resultado.",
    "ar": "Ar: ideias, conversa e conexões.",
    "água": "Água: emoção, intuição e empatia.",
}

COMBINA_ELEM = {  # elemento x elemento -> (nota 0-100, leitura)
    frozenset(["fogo"]): (88, "Dois fogos: paixão alta, faíscas também. Revezem o protagonismo."),
    frozenset(["terra"]): (90, "Duas terras: relação sólida e leal. Cuidado com a rotina apagar o romance."),
    frozenset(["ar"]): (86, "Dois ares: conversa infinita e muita amizade. Falta às vezes aterrissar os planos."),
    frozenset(["água"]): (89, "Duas águas: conexão emocional profunda. Atenção para não se afogarem juntos nas crises."),
    frozenset(["fogo", "ar"]): (92, "Fogo e ar: um alimenta o outro. Casal animado, social e cheio de planos."),
    frozenset(["terra", "água"]): (93, "Terra e água: segurança e afeto. Um dá chão, o outro dá alma."),
    frozenset(["fogo", "terra"]): (71, "Fogo e terra: ritmos diferentes. Quando combinam, um acelera e o outro sustenta."),
    frozenset(["fogo", "água"]): (68, "Fogo e água: atração intensa e brigas também. Paciência transforma vapor em força."),
    frozenset(["ar", "terra"]): (70, "Ar e terra: ideia encontra prática. Precisam traduzir a linguagem um do outro."),
    frozenset(["ar", "água"]): (72, "Ar e água: razão e emoção. Aprender a sentir e a explicar faz o casal crescer."),
}

RITUAL_ANO = {
    1: ("Eu começo, e o universo acompanha.", "Na virada, escreva num papel as 3 coisas que vai começar em 2027 e guarde na carteira o ano inteiro."),
    2: ("Eu confio no tempo das coisas.", "Na virada, faça um pedido junto com alguém que você ama. Ano 2 se realiza em dupla."),
    3: ("A minha voz abre caminhos.", "Na virada, mande uma mensagem para 3 pessoas que você admira. Ano 3 premia quem se mostra."),
    4: ("Tijolo por tijolo, eu construo.", "Na virada, organize a carteira e uma gaveta. Ano 4 começa com ordem."),
    5: ("Eu me permito o novo.", "Na virada, faça algo que nunca fez (lugar, roupa, comida). Ano 5 gosta de coragem."),
    6: ("O amor mora na minha casa.", "Na virada, acenda uma vela branca em casa e agradeça por cada pessoa da família."),
    7: ("A resposta está dentro de mim.", "Na virada, passe 10 minutos em silêncio antes da meia-noite e anote o que vier."),
    8: ("Eu mereço prosperar.", "Na virada, guarde uma nota de dinheiro na carteira e não gaste até o fim do ano."),
    9: ("Eu solto o que já foi.", "Na virada, escreva o que quer deixar em 2026 e rasgue o papel."),
}
RITUAL_ANO[11], RITUAL_ANO[22], RITUAL_ANO[33] = RITUAL_ANO[2], RITUAL_ANO[4], RITUAL_ANO[6]

COMBINADOS = {
    "fogo": "Dar espaço para o outro brilhar e não transformar toda conversa em disputa.",
    "terra": "Planejar juntos e também topar o improviso de vez em quando.",
    "ar": "Conversar sobre sentimentos, não só sobre ideias e planos.",
    "água": "Dizer o que sente na hora, antes de virar mágoa guardada.",
}
