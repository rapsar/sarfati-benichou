"""Positions relues dans les deux arbres privés. 2n = père, 2n + 1 = mère."""

PEDIGREES = {
    'sarfati': {
        1: 'P0136', 2: 'P0180', 3: 'P0181', 4: 'P0137', 5: 'P0138',
        6: 'P0157', 7: 'P0158', 8: 'P0139', 9: 'P0140', 10: 'P0141',
        11: 'P0142', 12: 'P0141', 13: 'P0142', 14: 'P0159', 15: 'P0160',
        30: 'P0165', 31: 'P0166',
    },
    'benichou': {
        1: 'P0001', 2: 'P0003', 3: 'P0002', 4: 'P0010', 5: 'P0011',
        6: 'P0004', 7: 'P0021', 8: 'P0012', 9: 'P0013', 10: 'P0014',
        11: 'P0015', 12: 'P0160', 13: 'P0161', 14: 'P0023', 15: 'P0026',
        16: 'P0143', 17: 'P0137', 18: 'P0147', 19: 'P0098', 20: 'P0016',
        21: 'P0017', 22: 'P0019', 23: 'P0020', 30: 'P0028', 31: 'P0029',
        34: 'P0141', 35: 'P0142', 36: 'P0148', 37: 'P0149', 38: 'P0104',
        39: 'P0103', 78: 'P0105', 79: 'P0106',
    },
}

# Le degré qualifie le lien à la génération précédente, même quand un acte
# nomme clairement les parents d'une occurrence dont l'identité reste probable.
RELATION_NOTES = {
    'sarfati': {9: 'À vérifier', 15: 'Probable'},
    'benichou': {
        15: 'Probable', 16: 'Probable', 17: 'Probable', 18: 'Probable',
        19: 'Probable', 21: 'À vérifier', 30: 'À vérifier', 31: 'À vérifier',
        37: 'À vérifier', 38: 'Probable', 39: 'Probable',
    },
}

# Occurrences équivalentes d'après les actes relus. Les rapprochements
# probables sont traités par des notes et des références, sans fusion.
EQUIVALENTS = {'benichou': {'P0021': ('P0005',), 'P0004': ('P0022',)}}

PUBLIC_SIBLINGS = {
    'sarfati': ('P0167', 'P0191', 'P0226', 'P0227', 'P0228', 'P0229', 'P0230', 'P0231', 'P0232', 'P0233', 'P0262', 'P0264'),
    'benichou': ('P0006', 'P0025', 'P0152', 'P0155', 'P0159'),
}

# Parents d’une personne figurant dans les fiches de fratrie.
ADDITIONAL_PARENTS = {
    ('sarfati', 'P0262'): ('P0137', 'P0138'),
    ('sarfati', 'P0264'): ('P0137', 'P0138'),
}

# Jacob et Léonie ont les mêmes parents dans les actes de naissance 155 et 67.
ADDITIONAL_SIBLINGS = {
    ('benichou', 'P0002'): ('P0006',),
    ('benichou', 'P0006'): ('P0002',),
}

DISPLAY_NAMES = {
    ('sarfati', 'P0191'): 'Jacob Korchia',
    ('sarfati', 'P0226'): 'Messaoud Corchia',
    ('sarfati', 'P0228'): 'Messaoud Sarfati',
    ('sarfati', 'P0229'): 'Joseph Sarfati',
    ('sarfati', 'P0232'): 'Fille sans prénom de Samuel Sarfati',
    ('benichou', 'P0002'): 'Léonie Blichaâ',
    ('benichou', 'P0004'): 'Eliaou Blichaâ',
    ('benichou', 'P0006'): 'Jacob Blichaâ',
    ('benichou', 'P0021'): 'Dnina Sebaoun',
    ('benichou', 'P0147'): 'Jacob Toubiana',
    ('benichou', 'P0148'): 'Jacob Toubiana',
    ('benichou', 'P0161'): 'Louna Cherqui',
}

CITY_ORDERS = {
    ('sarfati', 'P0136'): ('Oran', 'Blida', 'Paris'),
}

# Graphies attestées dans les transcriptions ou signalées dans les notes de
# lecture, en complément des relevés structurés du dépôt de recherche.
ADDITIONAL_NAME_READINGS = {
    ('sarfati', 'P0138'): (
        ('Nouna Korchia', 'S0121', ''),
        ('Nouna Korchia', 'S0122', ''),
    ),
    ('sarfati', 'P0139'): (('Messaoud Serfati', 'S0124', ''),),
    ('sarfati', 'P0157'): (('Chelomo Corchia', 'S0122', ''),),
    ('sarfati', 'P0158'): (('Semha Bent Kemmoun', 'S0122', ''),),
    ('benichou', 'P0021'): (
        ('Dmima Sebaoun', 'S0026', 'Lecture à vérifier'),
        ('Dennia bent Sanoum', 'S0040', 'Lecture à vérifier'),
    ),
}

# Le nom peut être lisible alors que le rattachement de l’acte reste probable.
PROBABLE_NAME_SOURCES = {
    ('sarfati', 'P0159'): ('S0034',),
    ('sarfati', 'P0160'): ('S0034',),
    ('sarfati', 'P0167'): ('S0247',),
    ('sarfati', 'P0191'): ('S0207',),
    ('sarfati', 'P0226'): ('S0205',),
}

UNCERTAIN_NAME_READINGS = {
    ('benichou', 'S0015', 'Azah Messaouda'),
    ('benichou', 'S0040', 'Dennia bent Sanoun'),
}

# Repères retenus à partir des transcriptions lorsqu'ils ne figurent pas dans
# les champs normalisés. Le libellé garde le degré de précision du document.
DATE_LABELS = {
    ('sarfati', 'P0139', 'death'): 'avant le 25 mars 1856',
    ('sarfati', 'P0264', 'birth'): '31 mai 1864 (date citée au mariage)',
    ('benichou', 'P0010', 'birth'): '1853 (jour à vérifier)',
    ('benichou', 'P0012', 'birth'): '1826 (rapporté)',
    ('benichou', 'P0013', 'birth'): 'vers 1827–1832',
    ('benichou', 'P0147', 'birth'): 'vers 1791–1792',
    ('benichou', 'P0137', 'birth'): 'vers 1805–1806',
}

# Notices nominatives concordant avec les dates et lieux de naissance des actes.
# Les liens donnent accès à l'index des décès de l'Insee et à ses références.
INDEXED_DEATHS = {
    ('sarfati', 'P0136'): {
        'date': '2002-09-18', 'place': 'Paris', 'district': 'Paris 14e', 'act': '1844',
        'url': 'https://www.acte-deces.fr/acte-de-deces-paris-14e-arrondissement-2002',
    },
    ('benichou', 'P0001'): {
        'date': '1996-05-24', 'place': 'Paris', 'district': 'Paris 12e', 'act': '922',
        'url': 'https://www.acte-deces.fr/acte-de-deces-paris-12e-arrondissement-1996',
    },
}

ADDITIONAL_SOURCES = {
    ('sarfati', 'P0136'): ('S0031', 'S0033'),
    ('sarfati', 'P0137'): ('S0248',),
    ('sarfati', 'P0138'): ('S0033', 'S0248'),
    ('sarfati', 'P0157'): ('S0031',),
    ('sarfati', 'P0167'): ('S0032', 'S0034'),
    ('benichou', 'P0012'): ('S0005',),
    ('benichou', 'P0013'): ('S0005',),
    ('benichou', 'P0026'): ('S0026', 'S0011'),
    ('benichou', 'P0137'): ('S0005',),
    ('benichou', 'P0147'): ('S0005', 'S0009', 'S0038'),
    ('benichou', 'P0098'): ('S0005', 'S0038'),
    ('benichou', 'P0103'): ('S0009',),
    ('benichou', 'P0104'): ('S0009',),
}

# Adresses transcrites ou relues dans l'index historique de la branche Benichou.
BENICHOU_ADDRESSES = (
    ((17,), '1838-08-30', '28, rue René Caillé (?), Alger', 'Domicile, lecture à confirmer', 'S0031'),
    ((18,), '1845-06-25', 'Rue de [nom à déchiffrer], n° 35 (?), Alger', 'Domicile et lieu du décès', 'S0032'),
    ((8, 17), '1851-05-20', '1, rue Médée, Alger', 'Domicile selon le mariage de 1851, rapprochement probable', 'S0005'),
    ((9, 19), '1851-05-20', 'Rue Médée, Alger', 'Domicile selon le mariage de 1851, rapprochement probable', 'S0005'),
    ((19,), '1872-02-02', '4, impasse Blondel (?), Alger', 'Lieu du décès', 'S0009'),
    ((15,), '1875-02-20', 'Rue Draïch ou Droich (?), Blida', 'Domicile, rapprochement probable', 'S0011'),
    ((9,), '1875-10-07', 'Rue Couchef (?), Blida', 'Domicile', 'S0012'),
    ((4, 5, 10, 11), '1875-10-07', 'Impasse de la rue Couchef (?), maison Galilouche (?), Blida', 'Domicile', 'S0012'),
    ((6, 7), '1876-07-07', '42, rue Abdallah, Blida', 'Domicile conjugal', 'S0014'),
    ((10, 11), '1876-12-16', 'Rue Couchef (?), maison Galilouche (?), Blida', 'Domicile conjugal', 'S0015'),
    ((2, 4, 5), '1877-08-31', 'Rue d’Alger, Blida', 'Domicile familial', 'S0033'),
    ((15,), '1889-01-09', 'Rue du Bey, maison Bali Elouche (?), Blida', 'Domicile et lieu du décès', 'S0022'),
    ((4, 5), '1891-11-28', 'Rue d’Alger, maison Daoud, Blida', 'Domicile conjugal', 'S0037'),
    ((6, 7), '1894-06-23', 'Rue du Cygne, maison Depardon (?), Blida', 'Domicile conjugal', 'S0026'),
    ((9,), '1903-03-03', 'Rue du Bey, maison Berber, Blida', 'Lieu du décès', 'S0038'),
    ((11,), '1903-03-07', 'Rue du Bey, maison Beder (?), Blida', 'Lieu du décès', 'S0029'),
    ((6,), '1904-04-17', 'Rue du Bey, maison Hamoud ben Chaouch, Blida', 'Lieu du décès', 'S0039'),
    ((1, 2, 3), '1905-12-10', '17, rue Lafayette, Blida', 'Domicile familial', 'S0030'),
)

BIOGRAPHIES = {
    ('sarfati', 'P0136'): 'Salomon naît à Oran, au foyer de Samuel Sarfati et de Sultana Corchia. La marge de son acte de naissance signale son mariage avec Adrienne Benichou à Blida le 22 mai 1936.',
    ('benichou', 'P0001'): 'Adrienne naît rue Lafayette, à Blida, au domicile de ses parents, Salomon Benichou et Léonie Blichaâ. Son mariage avec Salomon Sarfati est mentionné en marge de l’acte de naissance de ce dernier.',
    ('sarfati', 'P0180'): 'Né à Sidi-Bel-Abbès, Samuel travaille comme cigarier à Oran. Après son premier mariage avec Sultana Sabbah, il épouse Sultana Corchia, la mère de Salomon, en 1909.',
    ('sarfati', 'P0181'): 'Sultana naît à Oran et y épouse Samuel Sarfati en 1909. Son acte de mariage nomme ses parents, Chelomo Courchia et Simha ben Kemmoun.',
    ('sarfati', 'P0262'): 'Jacob, frère de Samuel Sarfati, naît à Sidi-Bel-Abbès. Il est cigarier lorsqu’il épouse Zohra Ben Soussan en 1888.',
    ('sarfati', 'P0264'): 'Messaoud est le frère de Samuel Sarfati et l’oncle de Salomon. Matelassier à Sidi-Bel-Abbès, il épouse Semha Kalfon en 1896.',
    ('benichou', 'P0003'): 'Né à Blida, Salomon est employé de commerce au moment de son mariage avec Léonie Blichaâ, en 1905. Leur fille Adrienne naît la même année.',
    ('benichou', 'P0002'): 'Léonie est couturière à Blida lors de son mariage avec Salomon Benichou et de la naissance d’Adrienne, en 1905.',
}

PROFILE_NOTES = {
    ('sarfati', 'P0136'): 'Le mariage est attesté par la mention marginale du 22 mai 1936. L’acte de mariage est encore recherché. Un souvenir transmis dans la famille indique que les parents de Salomon étaient cousins. La filiation retenue dans l’arbre précise ce lien. Samuel, fils de Nounna Courchia, et Sultana, fille de Chelomo Courchia, étaient cousins germains.',
    ('benichou', 'P0001'): 'L’acte de mariage du couple est encore recherché. La mention marginale figure dans l’acte de naissance de Salomon.',
    ('sarfati', 'P0137'): 'L’[acte de mariage n° 255](S0248), dressé à Sidi-Bel-Abbès le 16 décembre 1896, concerne son fils Messaoud Sarfati, né le 31 mai 1864, et Semha Kalfon. Il confirme le décès de Joseph le 5 mars 1891 et nomme Nouna Courcia comme mère du marié. L’âge de 72 ans au décès diverge de l’année 1824 citée au mariage. La filiation maternelle de Joseph reste incertaine. Son mariage de 1856 nomme Simha Dahan, présente et consentante. Son décès de 1891 nomme Emma Benichou. On ignore si les deux noms désignent la même personne.',
    ('sarfati', 'P0138'): 'Nounna et Chelomo sont frère et sœur. Leurs actes de mariage, en 1856 et 1866, nomment Jacob Courchia comme père. Leur mère est nommée Sultana bent Chouraki en 1856 et Soultana Chouraque en 1866. Nounna est présente au [mariage de son fils Messaoud](S0248) en décembre 1896. Son [acte de décès n° 578](S0251) la dit veuve de Joseph Serfati et fille de Jacob et de Sultana. Son mariage donne 1833 comme année de naissance. L’âge de 66 ans indiqué à son décès en 1898 situe sa naissance vers 1831–1832.',
    ('sarfati', 'P0141'): 'Jacob Courchia et Sultana bent Chouraki sont retenus comme parents de Nounna et de Chelomo. Le mariage de 1866 cite le décès de Jacob à Oran le 15 septembre 1852, ce qui concorde avec le mariage de 1856, où il est déjà décédé. Le nom du père, les graphies proches du nom de la mère et la naissance des deux enfants à Oran rendent l’identification du couple presque certaine.',
    ('sarfati', 'P0142'): 'Sultana bent Chouraki est nommée comme mère de Nounna en 1856 et sous la graphie Soultana Chouraque comme mère de Chelomo en 1866. Elle est présente et consentante aux deux mariages. Les deux actes donnent Jacob Courchia pour époux. L’identification de la même mère pour Nounna et Chelomo est presque certaine.',
    ('sarfati', 'P0157'): 'Chelomo et Nounna sont frère et sœur. Le mariage de Chelomo en 1866 nomme ses parents Jacob Courchia et Soultana Chouraque, appelée Sultana bent Chouraki dans le mariage de Nounna en 1856.',
    ('sarfati', 'P0158'): 'Son acte de mariage de 1866 cite sa naissance à Oran le 3 juillet 1841 et son inscription le même jour sous le n° 218. L’acte de naissance original reste à retrouver. Le décès a eu lieu le 4 mars 1899. Le mariage de sa fille en 1909 indique 1889, corrigé grâce à l’acte de décès retrouvé.',
    ('sarfati', 'P0160'): 'Le rapprochement entre la femme nommée au mariage de Simha et la défunte de 1867 reste probable. L’âge de 42 ans indiqué dans l’acte de décès situe sa naissance vers 1824–1825. L’acte nomme ses parents, Jacob Roubas et Messaouda Aknin.',
    ('sarfati', 'P0180'): 'Samuel et son épouse Sultana Corchia étaient cousins germains. Nounna Courchia, la mère de Samuel, était la sœur de Chelomo Courchia, le père de Sultana.',
    ('sarfati', 'P0181'): 'Sultana et son époux Samuel Sarfati étaient cousins germains. Chelomo Courchia, le père de Sultana, était le frère de Nounna Courchia, la mère de Samuel.',
    ('sarfati', 'P0262'): 'L’[acte de naissance n° 66](S0249) nomme Joseph Servati et Nouna Courcia. Au [mariage n° 165](S0250), Jacob et quatre témoins déclarent sous serment que « Servati » a été inscrit par erreur à la place de « Serfati ». L’acte de naissance nomme aussi un témoin Courcia, dont le prénom reste à vérifier, et le dit beau-frère de la mère.',
    ('sarfati', 'P0264'): 'L’[acte de mariage n° 255](S0248) cite sa naissance le 31 mai 1864. L’acte de naissance reste à retrouver. Il est distinct du Messaoud né en 1856. Au bas de l’[acte de décès de Nouna Courcia](S0251), le premier déclarant signe « Serfati Messaoud ». Le nom, le métier et la filiation rendent probable son identification au marié de 1896. La signature en caractères hébraïques à côté est attribuée à David Benzimra, second déclarant et ami de Nouna.',
    ('benichou', 'P0002'): 'L’acte de naissance donne le 6 avril 1882, et l’extrait cité au mariage le 5 avril. Le décès figure en marge de l’acte de naissance.',
    ('benichou', 'P0010'): 'Le mariage indique une naissance le 2 novembre 1853 et le décès le 5 novembre 1853. Le registre de naissance reste à consulter.',
    ('benichou', 'P0013'): 'L’année citée au mariage et les âges rapportés dans les actes ultérieurs divergent. La naissance reste approximative.',
    ('benichou', 'P0017'): 'Dans l’acte de décès de son fils Moïse, le nom de famille se lit « Azah ». La dernière lettre pourrait aussi être un k.',
    ('benichou', 'P0137'): 'L’identification de Meriam Sebeon à Marie bent Salomon ben Ameur, nommée dans le mariage de 1851, reste probable.',
    ('benichou', 'P0147'): 'Le rapprochement avec Jacob Tubiana, père de Yamina, est probable. Son père porte également le nom de Jacob Toubiana.',
    ('benichou', 'P0105'): 'Ce Jacob Toubiana est nommé comme père de Camire. Il appartient à une branche distincte de celle de l’autre Jacob Toubiana indiqué dans l’arbre.',
}
