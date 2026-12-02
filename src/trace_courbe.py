import os
import matplotlib.pyplot as plt
from src.mesures import agreger_csv

def tracer_courbe(chemin_csv, chemin_image):
    resultats = agreger_csv(chemin_csv)
    points = []
    taux_uniforme = None
    taux_glouton = None

    for cle, valeurs in resultats.items():
        politique, critere, T = cle
        pol_clean = str(politique).strip().lower()
        taux = float(valeurs[2])

        if pol_clean == "uniforme":
            taux_uniforme = taux
        elif pol_clean == "glouton":
            taux_glouton = taux
        else:
            try:
                t_val = float(T)
                if t_val > 0:  # Indispensable pour plt.xscale("log")
                    points.append((t_val, taux))
            except (ValueError, TypeError):
                continue

    if not points:
        print("Erreur : Aucun point valide trouvé pour tracer la courbe softmax.")
        return

    points.sort()
    xs = [p[0] for p in points]
    ys = [p[1] for p in points]

    plt.figure()
    plt.plot(xs, ys, marker="o", label="softmax")
    
    if taux_uniforme is not None:
        plt.axhline(taux_uniforme, linestyle="--", color="gray", label="uniforme")
    if taux_glouton is not None:
        plt.axhline(taux_glouton, linestyle=":", color="red", label="glouton (T = 0)")

    plt.xscale("log")
    plt.xlabel("Température T")
    plt.ylabel("Taux de succès")
    plt.title("compromis_10 : taux de succès en fonction de T")
    plt.legend()
    plt.grid(True, which="both", linestyle="--", alpha=0.5)

    dossier = os.path.dirname(chemin_image)
    if dossier:
        os.makedirs(dossier, exist_ok=True)
        
    plt.savefig(chemin_image)
    plt.show() 
    plt.close()

if __name__ == "__main__":
    tracer_courbe("resultats/compromis_10.csv", "resultats/courbe_temperature.png")
