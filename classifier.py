"""Catégorisation automatique des dépenses (TF-IDF + régression logistique)."""
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline

CATEGORIES = ["nourriture", "transport", "études", "loisirs", "factures"]
MODEL_PATH = "model.joblib"

SEED_DATA = {
    "nourriture": ["sandwich", "café", "pizza", "déjeuner restaurant", "kaftaji",
                   "chapati", "courses carrefour", "pain et lait", "jus", "makloub",
                   "fricassé", "petit déjeuner", "supermarché", "croissant"],
    "transport": ["taxi", "bus", "métro", "louage", "train", "essence", "uber",
                  "bolt", "carte transport", "ticket métro", "parking", "covoiturage"],
    "études": ["photocopies", "livre", "cahier", "stylo", "impression rapport",
               "frais inscription", "cours particulier", "calculatrice",
               "fournitures", "polycopié", "clé usb", "cartouche imprimante"],
    "loisirs": ["cinéma", "sortie café avec amis", "netflix", "jeu vidéo",
                "concert", "foot", "playstation", "plage", "billet spectacle",
                "abonnement spotify", "bowling", "shopping vêtements"],
    "factures": ["steg électricité", "sonede eau", "internet", "recharge téléphone",
                 "loyer", "facture téléphone", "ooredoo", "tunisie telecom",
                 "orange forfait", "assurance", "abonnement fibre", "charges"],
}


def _training_set(corrections=None):
    texts, labels = [], []
    for cat, examples in SEED_DATA.items():
        for ex in examples:
            texts.append(ex.lower())
            labels.append(cat)
    # Les corrections de l'utilisateur comptent triple (elles sont plus fiables)
    for label, cat in (corrections or []):
        for _ in range(3):
            texts.append(label.lower())
            labels.append(cat)
    return texts, labels


def train(corrections=None, save=True):
    texts, labels = _training_set(corrections)
    model = make_pipeline(
        TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4)),
        LogisticRegression(max_iter=1000, C=10),
    )
    model.fit(texts, labels)
    if save:
        joblib.dump(model, MODEL_PATH)
    return model


def load_or_train(corrections=None):
    try:
        return joblib.load(MODEL_PATH)
    except (FileNotFoundError, OSError):
        return train(corrections)


def predict(model, label):
    """Retourne (catégorie, confiance entre 0 et 1)."""
    probas = model.predict_proba([label.lower()])[0]
    best = probas.argmax()
    return model.classes_[best], float(probas[best])