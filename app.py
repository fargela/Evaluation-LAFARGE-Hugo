from flask import Flask, render_template, request, redirect, url_for, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///evenements.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Evenement(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    titre = db.Column(db.String(100), nullable=False)
    type_evenement = db.Column(db.String(50), nullable=False)
    date_proposee = db.Column(db.Date, nullable=False)
    lieu = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    date_soumission = db.Column(db.DateTime, default=datetime.now)


with app.app_context():
    db.create_all()


@app.route('/')
def index():
    evenements = Evenement.query.order_by(Evenement.date_proposee).all()
    return render_template('index.html', evenements=evenements)


@app.route('/ajouter', methods=['GET', 'POST'])
def ajouter():
    erreurs = []
    types = ['Conférence', 'Team building', 'Sortie', "Repas d'équipe", 'Autre']

    if request.method == 'POST':
        titre = request.form.get('titre', '').strip()
        type_evenement = request.form.get('type_evenement', '').strip()
        date_str = request.form.get('date_proposee', '').strip()
        lieu = request.form.get('lieu', '').strip()
        description = request.form.get('description', '').strip()

        if not titre:
            erreurs.append("Le titre est obligatoire")
        if not type_evenement:
            erreurs.append("Le type d'événement est obligatoire")
        if not date_str:
            erreurs.append("La date proposée est obligatoire")
        if not lieu:
            erreurs.append("Le lieu est obligatoire")

        date_proposee = None
        if date_str:
            try:
                date_proposee = datetime.strptime(date_str, '%Y-%m-%d').date()
            except ValueError:
                erreurs.append("Format de date invalide")

        if not erreurs and date_proposee:
            evenement = Evenement(
                titre=titre,
                type_evenement=type_evenement,
                date_proposee=date_proposee,
                lieu=lieu,
                description=description
            )
            db.session.add(evenement)
            db.session.commit()
            return redirect(url_for('index'))

    return render_template('ajouter.html', types=types, erreurs=erreurs)


@app.route('/supprimer/<int:id>')
def supprimer(id):
    evenement = db.get_or_404(Evenement, id)
    db.session.delete(evenement)
    db.session.commit()
    return redirect(url_for('index'))


@app.route('/api/evenements')
def api_evenements():
    aujourd_hui = datetime.now().date()
    evenements = Evenement.query.filter(
        Evenement.date_proposee >= aujourd_hui
    ).order_by(Evenement.date_proposee).limit(5).all()

    liste = []
    for e in evenements:
        liste.append({
            'id': e.id,
            'titre': e.titre,
            'type': e.type_evenement,
            'date_proposee': e.date_proposee.strftime('%Y-%m-%d'),
            'lieu': e.lieu,
            'description': e.description,
            'date_soumission': e.date_soumission.strftime('%Y-%m-%d')
        })

    return jsonify({'evenements': liste, 'total': len(liste)}), 200


if __name__ == '__main__':
    app.run(debug=True)
