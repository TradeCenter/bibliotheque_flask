# ============================================================
#  app.py — Application Flask - Bibliothèque
#  Pour démarrer : python app.py
#  Accès : http://127.0.0.1:5000
# ============================================================

from flask import Flask, render_template, request, redirect, url_for, flash
import mysql.connector
from mysql.connector import Error
from datetime import date

app = Flask(__name__)
app.secret_key = 'bibliotheque_secret_2025'  # Nécessaire pour les messages flash

# ============================================================
#  CONFIGURATION DE LA CONNEXION MYSQL
#  ⚠️ Modifie ces valeurs selon ton installation MySQL
# ============================================================
DB_CONFIG = {
    'host':     'localhost',
    'user':     'root',        # ← ton utilisateur MySQL
    'password': 'Gbele47',            # ← ton mot de passe MySQL
    'database': 'bibliotheque'
}

def get_connection():
    """Ouvre une connexion à la base de données."""
    return mysql.connector.connect(**DB_CONFIG)


# ============================================================
#  PAGE D'ACCUEIL
# ============================================================
@app.route('/')
def index():
    """Tableau de bord avec les statistiques générales."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Nombre total d'inscrits
        cursor.execute("SELECT COUNT(*) AS total FROM INSCRIT")
        nb_inscrits = cursor.fetchone()['total']

        # Nombre total de livres
        cursor.execute("SELECT COUNT(*) AS total FROM LIVRE")
        nb_livres = cursor.fetchone()['total']

        # Nombre d'emprunts en cours (non rendus)
        cursor.execute("SELECT COUNT(*) AS total FROM EMPRUNT WHERE Date_retour IS NULL")
        nb_emprunts = cursor.fetchone()['total']

        # Nombre d'alertes retard (> 10 jours)
        cursor.execute("""
            SELECT COUNT(*) AS total FROM EMPRUNT
            WHERE Date_retour IS NULL
            AND DATEDIFF(CURDATE(), DATE_ADD(Date_emprunt, INTERVAL Delai DAY)) > 10
        """)
        nb_retards = cursor.fetchone()['total']

        cursor.close()
        conn.close()

        return render_template('index.html',
            nb_inscrits=nb_inscrits,
            nb_livres=nb_livres,
            nb_emprunts=nb_emprunts,
            nb_retards=nb_retards
        )
    except Error as e:
        return render_template('erreur.html', message=str(e))


# ============================================================
#  INSCRITS — Liste + Ajout
# ============================================================
@app.route('/inscrits')
def liste_inscrits():
    """Affiche la liste de tous les inscrits."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM INSCRIT ORDER BY Nom")
        inscrits = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('inscrits.html', inscrits=inscrits)
    except Error as e:
        return render_template('erreur.html', message=str(e))


@app.route('/inscrits/ajouter', methods=['GET', 'POST'])
def ajouter_inscrit():
    """Formulaire pour ajouter un nouvel inscrit."""
    if request.method == 'POST':
        # Récupère les données du formulaire
        nom     = request.form['nom']
        prenoms = request.form['prenoms']
        adresse = request.form['adresse']
        phone   = request.form['phone']
        email   = request.form['email']

        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO INSCRIT (Nom, Prenoms, Adresse, Phone, Email)
                VALUES (%s, %s, %s, %s, %s)
            """, (nom, prenoms, adresse, phone, email))
            conn.commit()
            cursor.close()
            conn.close()
            flash('✅ Inscrit ajouté avec succès !', 'success')
            return redirect(url_for('liste_inscrits'))
        except Error as e:
            flash(f'❌ Erreur : {str(e)}', 'danger')

    return render_template('ajouter_inscrit.html')


# ============================================================
#  EMPRUNTS — Liste + Ajout + Retour
# ============================================================
@app.route('/emprunts')
def liste_emprunts():
    """Affiche tous les emprunts en cours."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT
                e.EMP_ID,
                e.Date_emprunt,
                e.Delai,
                e.Date_retour,
                e.REFERENCE,
                i.Nom,
                i.Prenoms,
                DATE_ADD(e.Date_emprunt, INTERVAL e.Delai DAY) AS Date_limite,
                CASE
                    WHEN e.Date_retour IS NOT NULL THEN 'Rendu'
                    WHEN CURDATE() > DATE_ADD(e.Date_emprunt, INTERVAL e.Delai DAY) THEN 'En retard'
                    ELSE 'En cours'
                END AS statut
            FROM EMPRUNT e
            JOIN INSCRIT i ON e.NUM_INSCRIT = i.NUM_INSCRIT
            ORDER BY e.Date_retour IS NOT NULL, e.Date_emprunt DESC
        """)
        emprunts = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('emprunts.html', emprunts=emprunts)
    except Error as e:
        return render_template('erreur.html', message=str(e))


@app.route('/emprunts/ajouter', methods=['GET', 'POST'])
def ajouter_emprunt():
    """Formulaire pour enregistrer un nouvel emprunt."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Liste des inscrits pour le menu déroulant
        cursor.execute("SELECT NUM_INSCRIT, Nom, Prenoms FROM INSCRIT ORDER BY Nom")
        inscrits = cursor.fetchall()

        # Liste des exemplaires disponibles (non empruntés)
        cursor.execute("""
            SELECT ex.REFERENCE, l.Titre
            FROM EXEMPLAIRE ex
            JOIN LIVRE l ON ex.LIV_ID = l.LIV_ID
            WHERE ex.REFERENCE NOT IN (
                SELECT REFERENCE FROM EMPRUNT WHERE Date_retour IS NULL
            )
            ORDER BY l.Titre
        """)
        exemplaires = cursor.fetchall()
        cursor.close()
        conn.close()

        if request.method == 'POST':
            reference   = request.form['reference']
            num_inscrit = request.form['num_inscrit']
            delai       = request.form['delai']

            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO EMPRUNT (Date_emprunt, Delai, REFERENCE, NUM_INSCRIT)
                VALUES (CURDATE(), %s, %s, %s)
            """, (delai, reference, num_inscrit))
            conn.commit()
            cursor.close()
            conn.close()
            flash('✅ Emprunt enregistré avec succès !', 'success')
            return redirect(url_for('liste_emprunts'))

        return render_template('ajouter_emprunt.html',
            inscrits=inscrits,
            exemplaires=exemplaires,
            today=date.today()
        )
    except Error as e:
        flash(f'❌ Erreur : {str(e)}', 'danger')
        return render_template('erreur.html', message=str(e))


@app.route('/emprunts/retour/<int:emp_id>')
def enregistrer_retour(emp_id):
    """Enregistre la date de retour d'un emprunt (déclenche le trigger score)."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            UPDATE EMPRUNT SET Date_retour = CURDATE()
            WHERE EMP_ID = %s AND Date_retour IS NULL
        """, (emp_id,))
        conn.commit()
        cursor.close()
        conn.close()
        flash('✅ Retour enregistré ! Le score de fidélité a été mis à jour.', 'success')
    except Error as e:
        flash(f'❌ Erreur : {str(e)}', 'danger')
    return redirect(url_for('liste_emprunts'))


# ============================================================
#  ALERTES RETARDS
# ============================================================
@app.route('/alertes')
def alertes_retards():
    """Liste les inscrits en retard de plus de 10 jours."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT
                i.Nom,
                i.Prenoms,
                i.Phone,
                i.Email,
                e.REFERENCE,
                e.Date_emprunt,
                e.Delai,
                DATE_ADD(e.Date_emprunt, INTERVAL e.Delai DAY) AS Date_limite,
                DATEDIFF(CURDATE(), DATE_ADD(e.Date_emprunt, INTERVAL e.Delai DAY)) AS jours_retard
            FROM INSCRIT i
            JOIN EMPRUNT e ON i.NUM_INSCRIT = e.NUM_INSCRIT
            WHERE e.Date_retour IS NULL
            AND DATEDIFF(CURDATE(), DATE_ADD(e.Date_emprunt, INTERVAL e.Delai DAY)) > 10
            ORDER BY jours_retard DESC
        """)
        retards = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('alertes.html', retards=retards)
    except Error as e:
        return render_template('erreur.html', message=str(e))


# ============================================================
#  STATISTIQUES AUTEURS (appel procédure stockée)
# ============================================================
@app.route('/stats')
def stats_auteurs():
    """Affiche les statistiques par auteur."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Liste des auteurs pour le menu déroulant
        cursor.execute("SELECT AUT_ID, Nom, Prenoms FROM AUTEUR ORDER BY Nom")
        auteurs = cursor.fetchall()
        cursor.close()
        conn.close()
        return render_template('stats.html', auteurs=auteurs, stats=None)
    except Error as e:
        return render_template('erreur.html', message=str(e))


@app.route('/stats/<int:aut_id>')
def stats_auteur_detail(aut_id):
    """Appelle la procédure sp_stats_auteur et affiche les résultats."""
    try:
        conn = get_connection()
        cursor = conn.cursor(dictionary=True)

        # Liste des auteurs (pour garder le menu affiché)
        cursor.execute("SELECT AUT_ID, Nom, Prenoms FROM AUTEUR ORDER BY Nom")
        auteurs = cursor.fetchall()

        # Nom de l'auteur sélectionné
        cursor.execute("SELECT Nom, Prenoms FROM AUTEUR WHERE AUT_ID = %s", (aut_id,))
        auteur = cursor.fetchone()

        # Nombre d'ouvrages
        cursor.execute("""
            SELECT COUNT(*) AS nb_ouvrages FROM ECRIRE WHERE AUT_ID = %s
        """, (aut_id,))
        nb_ouvrages = cursor.fetchone()['nb_ouvrages']

        # Nombre d'emprunts
        cursor.execute("""
            SELECT COUNT(emp.EMP_ID) AS nb_emprunts
            FROM EMPRUNT emp
            JOIN EXEMPLAIRE ex ON emp.REFERENCE = ex.REFERENCE
            JOIN LIVRE l ON ex.LIV_ID = l.LIV_ID
            JOIN ECRIRE ec ON l.LIV_ID = ec.LIV_ID
            WHERE ec.AUT_ID = %s
        """, (aut_id,))
        nb_emprunts = cursor.fetchone()['nb_emprunts']

        # Genre le plus fréquent
        cursor.execute("""
            SELECT t.Libelle AS genre, COUNT(*) AS freq
            FROM ECRIRE ec
            JOIN LIVRE l ON ec.LIV_ID = l.LIV_ID
            JOIN TYPE t ON l.TYP_ID = t.TYP_ID
            WHERE ec.AUT_ID = %s
            GROUP BY t.TYP_ID ORDER BY freq DESC LIMIT 1
        """, (aut_id,))
        genre_row = cursor.fetchone()
        genre = genre_row['genre'] if genre_row else 'N/A'

        cursor.close()
        conn.close()

        stats = {
            'auteur':      auteur,
            'nb_ouvrages': nb_ouvrages,
            'nb_emprunts': nb_emprunts,
            'genre':       genre
        }

        return render_template('stats.html', auteurs=auteurs, stats=stats, aut_id=aut_id)
    except Error as e:
        return render_template('erreur.html', message=str(e))


# ============================================================
#  DÉMARRAGE DE L'APPLICATION
# ============================================================
if __name__ == '__main__':
    app.run(debug=True)  # debug=True → recharge auto à chaque modification
