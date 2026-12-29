#!/usr/bin/env python3
"""Deixa cada página do site pronta para buscadores e IAs. Pode rodar quantas vezes quiser.

Uso, na raiz do repositório:  python3 .github/scripts/seo.py

Faz, a partir do dicionário PAGINAS e LIVROS abaixo:
  - título e descrição de cada página (title, description, og:, imagem de compartilhamento)
  - hreflang entre as páginas equivalentes em português, inglês e espanhol
  - dados estruturados (schema.org): autor, livros com ISBN e edições, trilha de navegação
  - sitemap.xml e llms.txt

Livro ou página nova: incluir aqui e rodar de novo. Sem preços de propósito: eles mudam
e ficam só no texto visível da página. Nunca incluir livro de pseudônimo.
"""
import html, json, os, re, subprocess, datetime

S = 'https://caminhodahumildade.com.br'
AUTOR = S + '/autor/#sergio-weydt'
UIC, AMB, AMC = 'https://loja.uiclap.com/titulo/', 'https://www.amazon.com.br/dp/', 'https://www.amazon.com/dp/'
P, K = 'https://schema.org/Paperback', 'https://schema.org/EBook'
LOJA = {'uiclap': UIC, 'br': AMB, 'com': AMC}

# grupo de tradução -> {idioma: página}
GRUPOS = [
    {'pt-BR': '/', 'en': '/en/', 'es': '/es/'},
    {'pt-BR': '/livros/', 'en': '/en/books/', 'es': '/es/libros/'},
    {'pt-BR': '/autor/', 'en': '/en/author/', 'es': '/es/autor/'},
    {'pt-BR': '/o-caminho/', 'en': '/en/the-path/', 'es': '/es/el-camino/'},
    {'pt-BR': '/livros/o-silencio/', 'en': '/en/books/the-silence/', 'es': '/es/libros/el-silencio/'},
    {'pt-BR': '/livros/o-sindicato-do-submundo/', 'en': '/en/books/the-underworld-syndicate/', 'es': '/es/libros/el-sindicato-del-inframundo/'},
    {'pt-BR': '/livros/o-dia-que-o-mundo-nao-acabou/', 'en': '/en/books/the-day-the-world-didnt-end/', 'es': '/es/libros/el-dia-que-el-mundo-no-se-acabo/'},
    {'pt-BR': '/livros/avioes-livro-de-colorir/', 'en': '/en/books/airplanes-coloring-book/'},
    {'pt-BR': '/livros/o-medo-nao-comanda-o-voo/', 'en': '/en/books/fear-is-not-in-command/', 'es': '/es/libros/el-miedo-no-comanda-el-vuelo/'},
    {'en': '/en/links/', 'es': '/es/links/'},
]

# página -> (idioma, título, descrição, imagem)
PAGINAS = {
 '/': ('pt-BR', 'Sérgio Weydt, escritor e aviador · O Caminho da Humildade',
       'Site oficial de Sérgio Weydt, autor de O Caminho da Humildade, O Silêncio, O dia que o mundo não acabou e O Sindicato do Submundo. Livros, eBooks e app gratuito.', 'autor-cafe.jpg'),
 '/livros/': ('pt-BR', 'Livros de Sérgio Weydt: romances, humildade e colorir aviação',
       'Todos os livros de Sérgio Weydt, impressos e em eBook: O Caminho da Humildade, O Silêncio, O dia que o mundo não acabou, O Sindicato do Submundo e livros de colorir.', 'capa-caminho-v2.jpg'),
 '/autor/': ('pt-BR', 'Quem é Sérgio Weydt: aviador, escritor, roteirista e ator',
       'Sérgio Weydt nasceu no Rio de Janeiro em 1960. Foi piloto de caça da Força Aérea Brasileira e piloto de linha aérea. Hoje escreve livros e roteiros e trabalha como ator.', 'autor.jpg'),
 '/o-caminho/': ('pt-BR', 'Como vencer o orgulho em 30 dias · O Caminho da Humildade',
       'Programa cristão de 30 dias para reconhecer o orgulho e praticar a humildade: reflexão de manhã, exercício durante o dia e oração à noite. Com app gratuito.', 'capa-caminho-v2.jpg'),
 '/livros/o-caminho-da-humildade/': ('pt-BR', 'O Caminho da Humildade, livro de Sérgio Weydt · 30 passos',
       'O Caminho da Humildade: 30 passos para vencer o orgulho e crescer por dentro. Une psicologia e espiritualidade cristã. Livro impresso, eBook Kindle e app gratuito.', 'capa-caminho-v2.jpg'),
 '/livros/caderno-de-exercicios/': ('pt-BR', 'Caderno de Exercícios de O Caminho da Humildade · Sérgio Weydt',
       'Caderno impresso que acompanha O Caminho da Humildade: uma página para cada um dos 30 dias, com o exercício do dia e o Termômetro do Orgulho.', 'capa-caderno-v2.jpg'),
 '/livros/o-silencio/': ('pt-BR', 'O Silêncio, romance de Sérgio Weydt · Quando a vergonha fala',
       'Um homem acusado de agressão prefere a prisão a revelar o papel que o inocentaria. O Silêncio, romance de Sérgio Weydt, em livro impresso e eBook Kindle.', 'capa-silencio-v2.jpg'),
 '/livros/o-sindicato-do-submundo/': ('pt-BR', 'O Sindicato do Submundo, trilogia de Sérgio Weydt',
       'O mito de Perséfone recontado como ficção científica: a herdeira de quem produz a comida do mundo desce ao submundo dos dados. Três eBooks e edição impressa completa.', 'capa-sindicato-v2.jpg'),
 '/livros/o-dia-que-o-mundo-nao-acabou/': ('pt-BR', 'O dia que o mundo não acabou, romance de Sérgio Weydt',
       'Marina trabalha há onze anos num supermercado e ajuda quem precisa quase sem pensar. Um romance sobre os limites da boa vontade. Livro impresso e eBook Kindle.', 'capa-dia-v2.jpg'),
 '/livros/o-medo-nao-comanda-o-voo/': ('pt-BR', 'Medo de avião? O medo não comanda o voo, livro de um aviador',
       'Livro de colorir para jovens e adultos com medo de voar: 30 desenhos, da manutenção ao desembarque, em que um aviador explica os sons e o cuidado por trás de cada voo.', 'capa-medo.jpg'),
 '/livros/colecao-asas-do-saber/': ('pt-BR', 'Livros de colorir de aviação · Coleção Asas do Saber',
       'Coleção Asas do Saber: livros de colorir sobre aviação, para crianças e adultos, conferidos por um piloto de verdade. Aviões, No aeroporto e O medo não comanda o voo.', 'capa-avioes-v2.jpg'),
 '/livros/avioes-livro-de-colorir/': ('pt-BR', 'Aviões: livro de colorir para crianças de 4 a 8 anos',
       '30 desenhos grandes e fáceis de aviões, helicópteros e aeroportos para crianças de 4 a 8 anos, com curiosidades de um piloto de verdade. Coleção Asas do Saber, volume 1.', 'capa-avioes-v2.jpg'),
 '/livros/no-aeroporto-livro-de-colorir/': ('pt-BR', 'No aeroporto: livro de colorir para crianças de 4 a 8 anos',
       'Do check-in à decolagem, 30 desenhos para colorir o aeroporto, da torre de controle ao cão farejador, com curiosidades de piloto. Coleção Asas do Saber, volume 2.', 'capa-aeroporto.jpg'),
 '/en/': ('en', 'Sergio Weydt, author and aviator · The Path of Humility',
       'Official site of Sergio Weydt, Brazilian author of The Path of Humility, The Silence, The Underworld Syndicate and The day the world didn’t end. Books and a free app.', 'autor-cafe.jpg'),
 '/en/books/': ('en', 'Books by Sergio Weydt: novels, sci-fi and The Path of Humility',
       'All books in English by Sergio Weydt, in paperback and Kindle: The Path of Humility, The Silence, The Underworld Syndicate, The day the world didn’t end and Airplanes.', 'capa-path-en.jpg'),
 '/en/author/': ('en', 'About Sergio Weydt: aviator, author, screenwriter and actor',
       'Sergio Weydt was born in Rio de Janeiro in 1960. He flew fighter jets in the Brazilian Air Force and then airliners. He now writes books and screenplays and works as an actor.', 'autor.jpg'),
 '/en/the-path/': ('en', 'How to overcome pride in 30 days · The Path of Humility',
       'A 30-day Christian program to recognize pride and practice humility: a morning reflection, a daily exercise and an evening prayer. Paperback, workbook, Kindle, free app.', 'capa-path-en.jpg'),
 '/en/books/the-silence/': ('en', 'The Silence, a novel by Sergio Weydt · When Shame Speaks for Us',
       'A falsely accused man chooses prison rather than show the paper that would clear him. The Silence, a novel by Sergio Weydt, in paperback and Kindle.', 'capa-silence-en.jpg'),
 '/en/books/the-underworld-syndicate/': ('en', 'The Underworld Syndicate, a Persephone retelling · Sergio Weydt',
       'The myth of Persephone retold as science fiction: the heiress of the company that feeds the world descends into the underworld of data. Complete trilogy in one volume.', 'capa-underworld.jpg'),
 '/en/books/the-day-the-world-didnt-end/': ('en', 'The day the world didn’t end, a novel by Sergio Weydt',
       'Marina has worked at a supermarket for eleven years and helps anyone in need almost without thinking. A novel about the limits of goodwill. Paperback and Kindle.', 'capa-theday-en.jpg'),
 '/en/books/airplanes-coloring-book/': ('en', 'Airplanes Coloring Book for Kids Ages 4-8, by a real pilot',
       '30 big, easy airplane, helicopter and airport drawings for kids ages 4 to 8, with fun facts from a real pilot. Wings of Knowledge Collection, Vol. 1. Paperback.', 'capa-airplanes-en.jpg'),
 '/en/books/fear-is-not-in-command/': ('en', 'Afraid of flying? Fear Is Not in Command, by a real pilot',
       'Coloring book for teens and adults with a fear of flying: 30 drawings, from maintenance to arrival, explained by a pilot. By Sergio Weydt. Paperback coming soon.', 'capa-fear-en.jpg'),
 '/en/links/': ('en', 'Links · Sergio Weydt, author of The Path of Humility',
       'Where to find the books, the free app and the profiles of Sergio Weydt, author of The Path of Humility, a 30-day program, and of novels.', 'autor.jpg'),
 '/es/': ('es', 'Sergio Weydt, escritor y aviador · El Camino de la Humildad',
       'Sitio oficial de Sergio Weydt, autor brasileño de El Camino de la Humildad, El silencio, El Sindicato del Inframundo y El día que el mundo no se acabó. Libros y app gratuita.', 'autor-cafe.jpg'),
 '/es/libros/': ('es', 'Libros de Sergio Weydt en español: novelas y humildad',
       'Todos los libros de Sergio Weydt en español, impresos y en Kindle: El Camino de la Humildad, El silencio, El Sindicato del Inframundo y El día que el mundo no se acabó.', 'capa-camino-es.jpg'),
 '/es/autor/': ('es', 'Quién es Sergio Weydt: aviador, escritor, guionista y actor',
       'Sergio Weydt nació en Río de Janeiro en 1960. Fue piloto de caza de la Fuerza Aérea Brasileña y piloto de línea aérea. Hoy escribe libros y guiones y trabaja como actor.', 'autor.jpg'),
 '/es/el-camino/': ('es', 'Cómo vencer el orgullo en 30 días · El Camino de la Humildad',
       'Programa cristiano de 30 días para reconocer el orgullo y practicar la humildad: reflexión por la mañana, ejercicio en el día y oración por la noche. Con app gratuita.', 'capa-camino-es.jpg'),
 '/es/libros/el-silencio/': ('es', 'El silencio, novela de Sergio Weydt · Cuando la vergüenza habla',
       'Un hombre acusado prefiere la cárcel antes que mostrar el papel que lo absolvería. El silencio, novela de Sergio Weydt, en libro impreso y Kindle.', 'capa-silencio-es.jpg'),
 '/es/libros/el-sindicato-del-inframundo/': ('es', 'El Sindicato del Inframundo, trilogía de Sergio Weydt',
       'El mito de Perséfone contado como ciencia ficción: la heredera de la empresa que alimenta al mundo desciende al inframundo de los datos. Trilogía completa en un volumen.', 'capa-sindicato-es.jpg'),
 '/es/libros/el-dia-que-el-mundo-no-se-acabo/': ('es', 'El día que el mundo no se acabó, novela de Sergio Weydt',
       'Marina trabaja desde hace once años en un supermercado y ayuda a quien lo necesita casi sin pensar. Una novela sobre los límites de la buena voluntad. Impreso y Kindle.', 'capa-eldia-es.jpg'),
 '/es/libros/el-miedo-no-comanda-el-vuelo/': ('es', '¿Miedo a volar? El miedo no comanda el vuelo, de un aviador',
       'Libro para colorear para jóvenes y adultos con miedo a volar: 30 dibujos, del mantenimiento al desembarque, explicados por un aviador. Impreso próximamente.', 'capa-miedo-es.jpg'),
 '/es/links/': ('es', 'Enlaces · Sergio Weydt, autor de El Camino de la Humildad',
       'Dónde encontrar los libros, la app gratuita y los perfiles de Sergio Weydt, autor de El Camino de la Humildad, un programa de 30 días, y de novelas.', 'autor.jpg'),
}

# livro: página, idioma, título, subtítulo, gênero, capa, edições (formato, nome, ISBN, loja, código, páginas), obra (liga traduções), coleção
LIVROS = [
 dict(id='caminho', pg='/livros/o-caminho-da-humildade/', l='pt-BR', t='O Caminho da Humildade', st='30 passos para vencer o orgulho e crescer por dentro', g=['Espiritualidade cristã','Autoajuda'], capa='capa-caminho-v2.jpg',
      ed=[(P,'978-65-02-52091-8',[('uiclap','ua224441/'),('br','B0HT8ZHVDG')],None),(K,None,[('br','B0HRQHNV2X')],None)]),
 dict(id='path', de='caminho', pg='/en/the-path/', l='en', t='The Path of Humility', st='30 steps to overcome pride and grow from within', g=['Christian spirituality','Self-help'], capa='capa-path-en.jpg',
      ed=[(P,'9798149098026',[('com','B0HV1BJS7Z')],None),(K,None,[('com','B0HRR9GTDP')],None)]),
 dict(id='camino', de='caminho', pg='/es/el-camino/', l='es', t='El Camino de la Humildad', st='30 pasos para vencer el orgullo y crecer por dentro', g=['Espiritualidad cristiana','Autoayuda'], capa='capa-camino-es.jpg',
      ed=[(P,'9798151720304',[('com','B0HVX6864Y')],None),(K,None,[('com','B0HRRFHSQG')],None)]),
 dict(id='caderno', pg='/livros/caderno-de-exercicios/', l='pt-BR', t='O Caminho da Humildade: Caderno de Exercícios', g=['Espiritualidade cristã'], capa='capa-caderno-v2.jpg',
      ed=[(P,'978-65-02-52090-1',[('uiclap','ua224462/'),('br','B0HT8VRLVS')],None)]),
 dict(id='workbook', de='caderno', pg='/en/the-path/', l='en', t='The Path of Humility: Workbook', g=['Christian spirituality'],
      ed=[(P,'9798149148943',[('com','B0HV1LZ7ZH')],None)]),
 dict(id='cuaderno', de='caderno', pg='/es/el-camino/', l='es', t='El Camino de la Humildad: Cuaderno de ejercicios', g=['Espiritualidad cristiana'],
      ed=[(P,'9798151723824',[('com','B0HVWS1M98')],None)]),
 dict(id='silencio', pg='/livros/o-silencio/', l='pt-BR', t='O Silêncio', st='Quando a vergonha fala por nós', g=['Romance'], capa='capa-silencio-v2.jpg',
      ed=[(P,'978-65-02-52678-1',[('uiclap','ua225602/'),('br','B0HT8VP7KX')],None),(K,None,[('br','B0FRMVZCLS')],None)]),
 dict(id='silence', de='silencio', pg='/en/books/the-silence/', l='en', t='The Silence', st='When Shame Speaks for Us', g=['Novel'], capa='capa-silence-en.jpg',
      ed=[(P,'9798145756784',[('com','B0HSWM3GCX')],None),(K,None,[('com','B0FXJ1RVFL')],None)]),
 dict(id='elsilencio', de='silencio', pg='/es/libros/el-silencio/', l='es', t='El silencio', st='Cuando la vergüenza habla por nosotros', g=['Novela'], capa='capa-silencio-es.jpg',
      ed=[(P,'9798145757118',[('com','B0HSWB2QHN')],None),(K,None,[('com','B0HSLTS3FK')],None)]),
 dict(id='sindicato', pg='/livros/o-sindicato-do-submundo/', l='pt-BR', t='O Sindicato do Submundo', g=['Ficção científica','Romance'], capa='capa-sindicato-v2.jpg',
      ed=[(P,'978-65-02-52115-1',[('uiclap','ua224581/'),('br','B0HT8RBQKB')],None)],
      vols=[('Semente Cibernética','B0FYHXZD25'),('Inverno Digital','B0FYK6ZD75'),('Equinócio Perpétuo','B0FYK5DY54')]),
 dict(id='underworld', de='sindicato', pg='/en/books/the-underworld-syndicate/', l='en', t='The Underworld Syndicate', g=['Science fiction'], capa='capa-underworld.jpg',
      ed=[(P,None,[('com','B0HS2LQWF1')],None),(K,None,[('com','B0HSLM5JNK')],None)]),
 dict(id='inframundo', de='sindicato', pg='/es/libros/el-sindicato-del-inframundo/', l='es', t='El Sindicato del Inframundo', g=['Ciencia ficción'], capa='capa-sindicato-es.jpg',
      ed=[(P,'9798147296721',[('com','B0HT9LJL1S')],None),(K,None,[('com','B0HML9RJ5X')],None)]),
 dict(id='dia', pg='/livros/o-dia-que-o-mundo-nao-acabou/', l='pt-BR', t='O dia que o mundo não acabou', g=['Romance'], capa='capa-dia-v2.jpg',
      ed=[(P,'978-65-02-52116-8',[('uiclap','ua224584/'),('br','B0HT8ZSGG9')],None),(K,None,[('br','B0HLR9Q6Q8')],None)]),
 dict(id='theday', de='dia', pg='/en/books/the-day-the-world-didnt-end/', l='en', t="The day the world didn't end", g=['Novel'], capa='capa-theday-en.jpg',
      ed=[(P,'9798154376577',[('com','B0HWZBZH49')],None),(K,None,[('com','B0HTKBLZQ3')],None)]),
 dict(id='eldia', de='dia', pg='/es/libros/el-dia-que-el-mundo-no-se-acabo/', l='es', t='El día que el mundo no se acabó', g=['Novela'], capa='capa-eldia-es.jpg',
      ed=[(P,'9798147308523',[('com','B0HT9SD8R1')],None),(K,None,[('com','B0HNH6D6MD')],None)]),
 dict(id='avioes', pg='/livros/avioes-livro-de-colorir/', l='pt-BR', t='Aviões: livro de colorir', g=['Livro de colorir','Aviação'], capa='capa-avioes-v2.jpg', col='1', idade='4-8',
      ed=[(P,'978-65-02-58808-6',[('uiclap','ua236506/')],72)]),
 dict(id='airplanes', de='avioes', pg='/en/books/airplanes-coloring-book/', l='en', t='Airplanes Coloring Book for Kids Ages 4-8', g=['Coloring book','Aviation'], capa='capa-airplanes-en.jpg', col='1', idade='4-8',
      ed=[(P,'9798154376775',[('com','B0HWZ68F3V')],None)]),
 dict(id='aeroporto', pg='/livros/no-aeroporto-livro-de-colorir/', l='pt-BR', t='No aeroporto: livro de colorir', g=['Livro de colorir','Aviação'], capa='capa-aeroporto.jpg', col='2', idade='4-8',
      ed=[(P,'978-65-02-60936-1',[('uiclap','ua240475/')],None)]),
 dict(id='medo', pg='/livros/o-medo-nao-comanda-o-voo/', l='pt-BR', t='O medo não comanda o voo', st='Entender o voo para dominar o medo de voar', g=['Livro de colorir','Medo de voar','Aviação'], capa='capa-medo.jpg', col='50',
      ed=[(P,'978-65-02-62870-6',[('uiclap','ua247519/')],68)]),
 # em breve (enviados à KDP em 29/12/2026): quando sair o link, preencher a loja com ('com','ASIN')
 dict(id='fear', de='medo', pg='/en/books/fear-is-not-in-command/', l='en', t='Fear Is Not in Command', st='Understand Flight and Master Your Fear of Flying', g=['Coloring book','Fear of flying','Aviation'], capa='capa-fear-en.jpg', col='50',
      ed=[(P,'9798158768828',[],68)]),
 dict(id='miedo', de='medo', pg='/es/libros/el-miedo-no-comanda-el-vuelo/', l='es', t='El miedo no comanda el vuelo', st='Entender el vuelo para dominar el miedo a volar', g=['Libro para colorear','Miedo a volar','Aviación'], capa='capa-miedo-es.jpg', col='50',
      ed=[(P,'9798158769962',[],68)]),
]
POR_ID = {b['id']: b for b in LIVROS}
bid = lambda b: f"{S}{b['pg']}#{b['id']}"
MENU = {'pt-BR': ('Início', 'Livros', '/', '/livros/'), 'en': ('Home', 'Books', '/en/', '/en/books/'), 'es': ('Inicio', 'Libros', '/es/', '/es/libros/')}
DIR_PROGRAMA = {'/en/the-path/', '/es/el-camino/'}
NOME = {'pt-BR': 'Sérgio Weydt', 'en': 'Sergio Weydt', 'es': 'Sergio Weydt'}


def pessoa(l):
    cargos = {'pt-BR': ['Escritor', 'Roteirista', 'Ator', 'Aviador'], 'en': ['Author', 'Screenwriter', 'Actor', 'Aviator'], 'es': ['Escritor', 'Guionista', 'Actor', 'Aviador']}[l]
    pg = {'pt-BR': '/autor/', 'en': '/en/author/', 'es': '/es/autor/'}[l]
    return {'@type': 'Person', '@id': AUTOR, 'name': NOME[l], 'alternateName': 'Sergio Weydt' if l == 'pt-BR' else 'Sérgio Weydt',
            'url': S + pg, 'image': S + '/img/autor.jpg', 'jobTitle': cargos, 'birthDate': '1960',
            'birthPlace': {'@type': 'Place', 'name': 'Rio de Janeiro, Brasil'}, 'nationality': {'@type': 'Country', 'name': 'Brasil'},
            'description': PAGINAS[pg][2],
            'sameAs': ['https://sergioweydt.com.br/', 'https://www.instagram.com/sergioweydt_ator/', 'https://www.instagram.com/caminhodahumildade/', 'https://www.youtube.com/@slweydt',
                       'https://www.linkedin.com/in/s%C3%A9rgio-weydt-7a04a272/', 'https://www.amazon.com/stores/Sergio-L.-Weydt/author/B0FYRPCLVL']}


def livro(b):
    d = {'@type': 'Book', '@id': bid(b), 'name': b['t'], 'url': S + b['pg'], 'inLanguage': b['l'], 'genre': b['g'], 'author': {'@id': AUTOR}}
    if b.get('st'): d['alternativeHeadline'] = b['st']
    if b.get('capa'):
        d['image'] = f"{S}/img/{b['capa']}"
        d['description'] = PAGINAS[b['pg']][2]
    if b.get('idade'): d['typicalAgeRange'] = b['idade']
    if b.get('col'):
        d['isPartOf'] = {'@type': 'BookSeries', 'name': {'pt-BR': 'Coleção Asas do Saber', 'en': 'Wings of Knowledge Collection', 'es': 'Colección Alas del Saber'}[b['l']], 'url': S + '/livros/colecao-asas-do-saber/'}
        d['position'] = b['col']
    if b.get('de'): d['translationOfWork'] = {'@id': bid(POR_ID[b['de']])}
    trad = [{'@id': bid(o)} for o in LIVROS if o.get('de') == b['id']]
    if trad: d['workTranslation'] = trad
    ed = []
    for i, (fmt, isbn, lojas, pags) in enumerate(b['ed']):
        e = {'@type': 'Book', '@id': bid(b) + ('-impresso' if fmt == P else '-ebook'), 'name': b['t'], 'bookFormat': fmt, 'inLanguage': b['l'], 'author': {'@id': AUTOR}}
        if lojas: e['sameAs'] = [LOJA[a] + c for a, c in lojas]
        if isbn: e['isbn'] = isbn.replace('-', '')
        if pags: e['numberOfPages'] = pags
        ed.append(e)
    d['workExample'] = ed
    if b.get('vols'):
        d['hasPart'] = [{'@type': 'Book', 'name': f"{b['t']}, volume {n}: {t}", 'position': n, 'bookFormat': K, 'inLanguage': b['l'], 'author': {'@id': AUTOR}, 'sameAs': AMB + a} for n, (t, a) in enumerate(b['vols'], 1)]
    return d


def grafo(pg):
    l, t, desc, img = PAGINAS[pg]
    inicio, livros, u0, ul = MENU[l]
    aqui = [b for b in LIVROS if b['pg'] == pg]
    tipo = 'ProfilePage' if pg in ('/autor/', '/en/author/', '/es/autor/') else 'CollectionPage' if pg in ('/livros/', '/en/books/', '/es/libros/', '/livros/colecao-asas-do-saber/') else 'WebPage'
    pag = {'@type': tipo, '@id': S + pg, 'url': S + pg, 'name': t, 'description': desc, 'inLanguage': l, 'isPartOf': {'@id': S + '/#site'}, 'primaryImageOfPage': {'@type': 'ImageObject', 'url': f'{S}/img/{img}'}}
    if tipo == 'ProfilePage': pag['mainEntity'] = {'@id': AUTOR}
    elif aqui: pag['mainEntity'] = {'@id': bid(aqui[0])}
    elif pg == '/livros/colecao-asas-do-saber/':
        pag['mainEntity'] = {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'url': S + b['pg'], 'name': b['t']} for i, b in enumerate([b for b in LIVROS if b.get('col') and b['l'] == l], 1)]}
    elif tipo == 'CollectionPage':
        pag['mainEntity'] = {'@type': 'ItemList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'url': S + b['pg'], 'name': b['t']} for i, b in enumerate([b for b in LIVROS if b['l'] == l and b.get('capa')], 1)]}
    g = [{'@type': 'WebSite', '@id': S + '/#site', 'url': S + '/', 'name': 'Sérgio Weydt', 'alternateName': ['Sergio Weydt', 'O Caminho da Humildade'], 'inLanguage': ['pt-BR', 'en', 'es'], 'publisher': {'@id': AUTOR}}, pag, pessoa(l)] + [livro(b) for b in aqui]
    if pg in ('/o-caminho/', '/en/the-path/', '/es/el-camino/'):
        g.append({'@type': 'WebApplication', '@id': S + '/app/#app', 'name': {'pt-BR': 'O Caminho da Humildade', 'en': 'The Path of Humility', 'es': 'El Camino de la Humildad'}[l], 'url': S + '/app/',
                  'applicationCategory': 'LifestyleApplication', 'operatingSystem': 'Web', 'inLanguage': ['pt-BR', 'en', 'es'], 'isAccessibleForFree': True, 'author': {'@id': AUTOR}})
    if pg != u0:
        trilha = [(inicio, u0)]
        if pg.startswith(ul) and pg != ul: trilha.append((livros, ul))
        trilha.append((aqui[0]['t'] if aqui else t.split(' · ')[0].split(':')[0], pg))
        g.append({'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': n, 'item': S + u} for i, (n, u) in enumerate(trilha, 1)]})
    return {'@context': 'https://schema.org', '@graph': g}


def arq(pg): return pg.strip('/') + ('/' if pg != '/' else '') + 'index.html'
def grupo(pg): return next((g for g in GRUPOS if pg in g.values()), None)


def aplicar(pg):
    s = open(arq(pg), encoding='utf-8').read()
    l, t, desc, img = PAGINAS[pg]
    e = lambda x: html.escape(x, quote=True)
    cab, resto = s.split('</head>', 1)
    cab = re.sub(r'<!-- buscas -->.*?<!-- /buscas -->\n?', '', cab, flags=re.S)
    cab = re.sub(r'<title>.*?</title>\n?', '', cab, flags=re.S)
    cab = re.sub(r'<meta (?:name="(?:description|robots|author|twitter:[^"]*)"|property="og:[^"]*")[^>]*>\n?', '', cab)
    cab = re.sub(r'<link rel="(?:canonical|alternate)"[^>]*>\n?', '', cab)
    linhas = ['<!-- buscas -->', f'<title>{e(t)}</title>', f'<meta name="description" content="{e(desc)}">', f'<meta name="author" content="{NOME[l]}">',
              '<meta name="robots" content="index, follow, max-image-preview:large, max-snippet:-1">', f'<link rel="canonical" href="{S}{pg}">']
    g = grupo(pg)
    if g:
        linhas += [f'<link rel="alternate" hreflang="{k}" href="{S}{v}">' for k, v in g.items()]
        linhas.append(f'<link rel="alternate" hreflang="x-default" href="{S}{g.get("en") if "pt-BR" not in g else g["pt-BR"]}">')
    og = 'book' if any(b['pg'] == pg for b in LIVROS) else 'profile' if '/aut' in pg else 'website'
    linhas += [f'<meta property="og:{k}" content="{e(v)}">' for k, v in [('title', t), ('description', desc), ('type', og), ('site_name', NOME[l]), ('locale', {'pt-BR': 'pt_BR', 'en': 'en_US', 'es': 'es_ES'}[l]), ('url', S + pg), ('image', f'{S}/img/{img}')]]
    linhas.append('<meta name="twitter:card" content="summary_large_image">')
    js = json.dumps(grafo(pg), ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
    linhas += [f'<script type="application/ld+json">{js}</script>', '<!-- /buscas -->']
    m = re.search(r'<meta name="viewport"[^>]*>\n', cab)
    cab = cab[:m.end()] + '\n'.join(linhas) + '\n' + cab[m.end():]
    if g:  # menu de idioma leva à mesma página no outro idioma
        for k, v in g.items():
            resto = re.sub(r'<a href="[^"]*" lang="%s" hreflang="%s"' % (k, k), f'<a href="{v}" lang="{k}" hreflang="{k}"', resto)
    novo = cab + '</head>' + resto
    if novo != s: open(arq(pg), 'w', encoding='utf-8').write(novo)


def data(pg):
    f = arq(pg)
    if not subprocess.run(['git', 'status', '--porcelain', f], capture_output=True, text=True).stdout.strip():
        d = subprocess.run(['git', 'log', '-1', '--format=%cs', '--', f], capture_output=True, text=True).stdout.strip()
        if d: return d
    return datetime.date.today().isoformat()


def sitemap():
    x = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">']
    for pg, (l, t, d, img) in PAGINAS.items():
        x.append(f'<url><loc>{S}{pg}</loc><lastmod>{data(pg)}</lastmod>')
        for k, v in (grupo(pg) or {}).items(): x.append(f'<xhtml:link rel="alternate" hreflang="{k}" href="{S}{v}"/>')
        x.append(f'<image:image><image:loc>{S}/img/{img}</image:loc></image:image></url>')
    x.append(f'<url><loc>{S}/app/</loc></url>\n</urlset>\n')
    open('sitemap.xml', 'w', encoding='utf-8').write('\n'.join(x))


def llms():
    x = ['# Sérgio Weydt', '', '> ' + PAGINAS['/autor/'][2], '', 'Site oficial do autor (official author site), em português, inglês e espanhol. Grafia internacional do nome: Sergio Weydt.', '']
    for l, tit in (('pt-BR', 'Livros em português'), ('en', 'Books in English'), ('es', 'Libros en español')):
        x += [f'## {tit}', '']
        for b in LIVROS:
            if b['l'] != l: continue
            nome = b['t'] + (f": {b['st']}" if b.get('st') else '')
            isbn = '; '.join('ISBN ' + e[1] for e in b['ed'] if e[1])
            desc = PAGINAS[b['pg']][2] if b.get('capa') else ''
            x.append(f"- [{nome}]({S}{b['pg']}): " + ' '.join(p for p in (desc, isbn + '.' if isbn else '') if p))
        x.append('')
    x += ['## Sobre o autor e o programa', '', f'- [Biografia]({S}/autor/)', f'- [Biography]({S}/en/author/)', f'- [Biografía]({S}/es/autor/)', f'- [Programa de 30 dias]({S}/o-caminho/)', f'- [Aplicativo gratuito, sem cadastro]({S}/app/)', '- [Site de ator e roteirista](https://sergioweydt.com.br/)', '']
    open('llms.txt', 'w', encoding='utf-8').write('\n'.join(x))


if __name__ == '__main__':
    for pg in PAGINAS:
        if os.path.exists(arq(pg)): aplicar(pg)
        else: print('FALTA a página', pg)
    sitemap(); llms()
    achadas = {('/' + f[:-10]) for f in subprocess.run(['git', 'ls-files', '--cached', '--others', '--exclude-standard', '*index.html'], capture_output=True, text=True).stdout.split()}
    for f in sorted(achadas - set(PAGINAS) - {'/app/', '/teleprompter/'}): print('AVISO: página fora da lista de buscas:', f)
