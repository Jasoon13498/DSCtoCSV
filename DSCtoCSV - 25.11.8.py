"""
DSCtoCSV - Jason SURY - 08/11/2025

Ce script permet de lire, segmenter, visualiser et exporter au format CSV des données issues
d'essais DSC et exportés au format TXT par le logiciel Universal Analysis (TA).

Creative Commons Attribution - Pas d’Utilisation Commerciale - Partage dans les Mêmes
Conditions 4.0 International (CC BY-NC-SA 4.0) - https://creativecommons.org/licenses/by-nc-sa/4.0/

Conditions de partage et d'utilisation :
- Ce code est partagé à titre informatif et éducatif.
- Toute utilisation, modification ou redistribution doit mentionner explicitement l'auteur original (Jason SURY).
- Ce code ne doit pas être utilisé à des fins commerciales sans autorisation écrite préalable.
- L'auteur ne peut être tenu responsable des résultats obtenus ou des dommages causés par l'utilisation de ce script.
- Les utilisateurs sont invités à vérifier et valider les résultats par leurs propres moyens.
"""


### VARIABLES ###
#root = r'C:\Adresse\De\Vos\Fichiers\txt' # Adresse contenant les fichiers txt
root = r'C:\Users\Jason Sury\Downloads\DATA\004335609A\Step2\RAW'
T_min = 180 # Température min (°C) - représentation graphique uniquement
T_max = 240 # Température max (°C) - représentation graphique uniquement
HF_min = -2 # HeatFlow min (mW/g) - représentation graphique uniquement
HF_max = 2.5 # HeatFlow max (mW/g) - représentation graphique uniquement


### LIBRAIRIES ###
import numpy as np
import matplotlib.pyplot as plt
import csv
import os


### FUNCTIONS ###
def find_keyword_in_file(file_name, keyword):
    """
    Lit un fichier texte et retourne le numéro de la ligne où un mot donné apparaît.
    Args:
        file_name (str): Le chemin vers le fichier .txt à lire.
        keyword (str): Le mot à rechercher dans le fichier.
    Returns:
        int: Le numéro de la ligne (1-indexé) où le mot apparaît, ou None si non trouvé.
    """
    encoding_types = ['utf-8', 'utf-16', 'latin-1', 'windows-1252']
    for encoding in encoding_types:
        try:
            with open(file_name, 'r', encoding=encoding) as file:
                for line_idx, line in enumerate(file, start=1):
                    if keyword in line:
                        return line_idx
            break  # Si l'encodage fonctionne mais le mot n'est pas trouvé
        except UnicodeDecodeError:
            continue  # On essaie le prochain encodage
    return None

def read_data_from_txt(file_name, line_start_idx):
    """
    Lit un fichier texte à partir d'une ligne donnée et extrait les trois premières valeurs numériques de chaque ligne.
    Les valeurs sont stockées en tant que float, mais peuvent être affichées avec une virgule.

    Args:
        file_name (str): Chemin vers le fichier .txt à lire.
        line_start_idx (int): Numéro de la ligne à partir de laquelle commencer la lecture (1-indexé).

    Returns:
        tuple: Trois listes contenant respectivement les 1ère, 2ème et 3ème valeurs de chaque ligne lue (en float).
    """
    list_time = []
    list_temp = []
    list_hf = []
    encoding_types = ['utf-8', 'utf-16', 'latin-1', 'windows-1252']

    for encoding in encoding_types:
        try:
            with open(file_name, 'r', encoding=encoding) as file:
                for line_idx, line in enumerate(file, start=1):
                    if line_idx >= line_start_idx:
                        value = line.strip().split()
                        if len(value) >= 3:
                            list_time.append(float(value[0]))
                            list_temp.append(float(value[1]))
                            list_hf.append(float(value[2]))
            break  # Si l'encodage fonctionne, on sort de la boucle
        except UnicodeDecodeError:
            continue  # On essaie le prochain encodage

    return list_time, list_temp, list_hf

def find_value_after_keyword(file_name, keyword):
    """
    Lit un fichier texte et retourne la première valeur numérique trouvée après un mot-clé donné.
    Args:
        file_name (str): Le chemin vers le fichier .txt à lire.
        keyword (str): Le mot-clé à rechercher dans le fichier.
    Returns:
        float: La valeur numérique trouvée après le mot-clé, ou None si non trouvée.
    """
    encoding_types = ['utf-8', 'utf-16', 'latin-1', 'windows-1252']
    for encoding in encoding_types:
        try:
            with open(file_name, 'r', encoding=encoding) as file:
                for line in file:
                    if keyword in line:
                        # On divise la ligne en mots
                        words = line.strip().split()
                        # On cherche l'indice du mot-clé
                        try:
                            idx = words.index(keyword)
                            # On essaie de convertir le mot suivant en float
                            return float(words[idx + 1])
                        except (ValueError, IndexError):
                            continue  # Si la conversion échoue ou si le mot-clé est en fin de ligne
            break  # Si l'encodage fonctionne mais le mot-clé n'est pas trouvé
        except UnicodeDecodeError:
            continue  # On essaie le prochain encodage
    return None

def total_files(root, extension):
    """
    Retourne la liste des noms de fichiers d'une extension donnée (.txt ou .csv)
    présents dans un dossier donné, sans leur extension.

    Paramètres :
        root (str) : chemin du dossier à explorer.
        extension (str) : extension de fichier à rechercher (ex: '.txt' ou '.csv').

    Retour :
        list[str] : liste contenant les noms des fichiers trouvés (sans extension).
    """
    files = []
    extension = extension.lower().strip()  # sécurité : normalisation

    if not extension.startswith('.'):
        extension = '.' + extension  # permet d'appeler avec 'txt' ou 'csv'

    if os.path.isdir(root):
        for element in os.listdir(root):
            path = os.path.join(root, element)
            # Vérifie que c'est un fichier ET qu'il correspond à l'extension choisie
            if os.path.isfile(path) and element.lower().endswith(extension):
                # Retire l'extension
                name_no_extension = os.path.splitext(element)[0]
                files.append(name_no_extension)
    else:
        print(f"Erreur : le dossier '{root}' n'existe pas.")

    return files

def creat_subfolder_csv(root):
    """
    Crée un sous-dossier nommé 'CSV' dans le dossier spécifié.

    Paramètre :
        root (str) : chemin du dossier dans lequel créer le sous-dossier.

    Retour :
        str : chemin complet du sous-dossier créé.
    """
    if not os.path.isdir(root):
        print(f"Erreur : le dossier parent '{root}' n'existe pas.")
        return None

    # Chemin complet du sous-dossier à créer
    csv_path = os.path.join(root, "CSV")

    # Crée le dossier seulement s'il n'existe pas déjà
    if not os.path.exists(csv_path):
        os.makedirs(csv_path)

    return csv_path


### MAIN CODE ###
csv_path = creat_subfolder_csv(root)
txt_files = total_files(root, '.txt')
csv_files = total_files(csv_path, '.csv')

new_file = [] # Nouvelle liste pour stocker les fichiers présents en .txt mais pas en .csv
for i in txt_files: # Comparaison des deux listes
    if i not in csv_files:
        new_file.append(i)

for file_name in new_file:
    file = rf'{root}\{file_name}.txt'
    output_csv = rf'{csv_path}\{file_name}.csv'
    line_OrgFile_keyword = find_keyword_in_file(file, "OrgFile")
    list_time, list_temp, list_hf = read_data_from_txt(file, line_OrgFile_keyword + 2)
    mass = find_value_after_keyword(file, "Size")

    for i in range(len(list_hf)):
        list_hf[i] = -list_hf[i] / mass

    i = 0
    while i < len(list_time):
        if list_time[i] < 0:  # Supprimer si la valeur est négative
            del list_time[i], list_temp[i], list_hf[i]
        elif i > 0 and list_time[i] < list_time[
            i - 1]:  # Sinon, vérifier si la valeur est décroissante (à partir de i=1)
            del list_time[i], list_temp[i], list_hf[i]
        else:
            i += 1

    list_dt = []
    for i in range(len(list_time)):
        list_dt.append(list_time[i] - list_time[i - 1])
    dt_median = round(np.median(list_dt), 3)

    list_segments_info = []  # Liste finale avec [idx_segment, start_segment, end_segment]
    segment_starts = [0]  # Trouver les indices de début de segment
    for i in range(len(list_time) - 1):
        if list_time[i + 1] - list_time[i] > (dt_median * 10):
            segment_starts.append(i + 1)
    segment_starts.append(len(list_time))  # Ajouter la fin de la dernière segment

    for idx, start in enumerate(segment_starts[:-1]):  # Construire la liste des segments
        end = segment_starts[idx + 1] - 1  # -1 car end est inclusif
        list_segments_info.append([idx + 1, start, end])

    # Initialisation des segments
    for seg_info in list_segments_info:
        idx_segment, start, end = seg_info
        # Création dynamique des variables seg_1, seg_2, etc.
        globals()[f"seg_{idx_segment}"] = [
            list_time[start:end + 1],  # Sous-liste pour list_time
            list_temp[start:end + 1],  # Sous-liste pour list_temp
            list_hf[start:end + 1]  # Sous-liste pour list_hf
        ]

    with open(output_csv, 'w', newline='') as csvfile:
        writer = csv.writer(csvfile)

        # Première ligne d'en-tête (noms des colonnes)
        header1 = []
        for seg_info in list_segments_info:
            header1.extend(["Time", "Temperature", "Normalized Heat Flow"])
        writer.writerow(header1)

        # Deuxième ligne d'en-tête (unités)
        header2 = []
        for seg_info in list_segments_info:
            header2.extend(["mins", "°C", "mW/g"])
        writer.writerow(header2)

        # Trouver la longueur maximale des segments pour aligner les lignes
        max_length = max(end - start + 1 for _, start, end in list_segments_info)

        # Écrire les données ligne par ligne
        for i in range(max_length):
            row = []
            for seg_info in list_segments_info:
                idx_segment, start, end = seg_info
                seg = globals()[f"seg_{idx_segment}"]
                # Récupérer les valeurs si elles existent, sinon laisser vide
                for j in range(3):  # Pour les 3 sous-listes (time, temp, hf)
                    if i < len(seg[j]):
                        row.append(seg[j][i])
                    else:
                        row.append("")
            writer.writerow(row)

    # Tracé de list_temp en fonction de list_hf
    for seg_info in list_segments_info:
        idx_segment, start, end = seg_info
        seg = globals()[f"seg_{idx_segment}"]
        plt.plot(seg[1], seg[2], label=f"Segment {idx_segment}", linewidth=1)

    # Limiter les axes
    plt.xlim(T_min, T_max)
    plt.ylim(HF_min, HF_max)

    # Ajouter un texte dans un encadré
    plt.text(
        0.95, 0.1,  # Position relative (coin supérieur droit)
        f"Masse = {mass} mg",
        transform=plt.gca().transAxes,  # Coordonnées relatives au graphique
        bbox=dict(facecolor='white', alpha=0.8, edgecolor='gray'),  # Style de l'encadré
        ha='right', va='top'  # Alignement du texte
    )

    plt.xlabel('Température (°C)')
    plt.ylabel('Flux de chaleur (mW/g)')
    plt.title(rf'Flux de chaleur vs Température ({file_name})')
    plt.grid(True)
    plt.savefig(rf'{csv_path}\{file_name}.jpg', dpi=300)
    plt.show()