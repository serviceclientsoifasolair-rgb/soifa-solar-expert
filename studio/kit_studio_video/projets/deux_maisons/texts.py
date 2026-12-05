# Texte voix (Souafa = prononciation) et texte écran (sous-titres)
VO = [
 ("v00","Groupe Souafa Solaire. Nous construisons. Nous équipons. Nous alimentons."),
 ("v01","Aujourd'hui : deux maisons identiques, trois kits identiques… et pourtant, une seule bonne réponse."),
 ("v02","Même puissance. Même batterie. Trois prix différents. Alors… lequel choisir ?"),
 ("v03","Chapitre un. Voici deux maisons identiques : même surface, mêmes pièces, même toiture."),
 ("v04","Dans la première, la famille part tôt le matin et rentre le soir. Presque tout se consomme après le coucher du soleil."),
 ("v05","Dans la seconde, on travaille à la maison : congélateur pour le commerce, climatisation, pompe à eau… en pleine journée."),
 ("v06","Mêmes murs… mais deux courbes de consommation complètement différentes."),
 ("v07","Chapitre deux. Sur la fiche, on lit : onze kVA, vingt kilowattheures."),
 ("v08","Les kVA, c'est la puissance : combien d'appareils peuvent tourner en même temps."),
 ("v09","Les kilowattheures, c'est l'énergie stockée : pendant combien de temps la batterie tient."),
 ("v10","Pour la première maison, c'est la batterie qui compte : elle doit tenir toute la nuit."),
 ("v11","Pour la seconde, ce sont la puissance et les panneaux : tout tourne en même temps, en plein soleil."),
 ("v12","Le même kit peut donc être trop grand pour l'une… et trop juste pour l'autre."),
 ("v13","Chapitre trois. Trois kits affichent exactement les mêmes chiffres. Pourtant, leurs prix ne sont pas les mêmes."),
 ("v14","Ce que la fiche ne montre pas : la qualité des composants, les protections, le câblage, l'installation… et le suivi."),
 ("v15","Le moins cher n'est pas toujours une économie. Et le plus cher n'est pas toujours le bon choix pour vous."),
 ("v16","Chapitre quatre. La bonne méthode, c'est l'étude de votre besoin réel."),
 ("v17","Chez Souafa Solaire, nos ingénieurs visitent votre chantier, listent vos appareils et vos horaires, puis dessinent votre plan électrique."),
 ("v18","Vous recevez un devis unique, sans surprise. Et un seul interlocuteur pour la fourniture, l'installation, l'entretien et le suivi."),
 ("v19","Résultat : vous payez pour ce dont vous avez vraiment besoin. Ni plus… ni moins."),
 ("v20","Nos partenaires Solis et Deye, notre propre stock de matériel, et une réponse en moins de vingt-quatre heures."),
 ("v21","Demandez votre étude ou votre devis : sur WhatsApp, par téléphone aux Comores, par e-mail, ou sur notre site."),
 ("v22","Notre présence remplace votre absence. Cent pour cent confiance."),
 ("v23","Vous n'êtes pas encore abonné ? Abonnez-vous, aimez et partagez pour aider les autres. Ici, on vous apprend le solaire… pour ne plus vous faire avoir."),
]
def screen(s):
    return (s.replace("Souafa Solaire","SoifaSolaïR").replace("onze kVA","11 kVA").replace("vingt kilowattheures","20 kWh")
             .replace("vingt-quatre heures","24 h").replace("Cent pour cent","100 %"))
