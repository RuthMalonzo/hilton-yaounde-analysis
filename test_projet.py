import time
import random
import pandas as pd
import matplotlib.pyplot as plt

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────
URL = "https://www.tripadvisor.fr/Hotel_Review-g293773-d301987-Reviews-Hilton_Yaounde-Yaounde_Centre_Region.html"
MAX_REVIEWS = 300  # Hilton a plus d'avis disponibles


# ─────────────────────────────────────────────
# DRIVER
# ─────────────────────────────────────────────
def create_driver():
    options = Options()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument(
        "--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
    driver = webdriver.Chrome(options=options)
    return driver


# ─────────────────────────────────────────────
# EXTRACTION
# ─────────────────────────────────────────────
def extract_reviews(driver, page_num):
    js = """
    const cards = document.querySelectorAll("div[data-test-target='HR_CC_CARD']");
    const results = [];

    cards.forEach((card, index) => {
        const r = {
            hotel: "Hilton Yaoundé",
            commentaire: "N/A",
            note: "N/A",
            position: index + 1
        };

        // ── NOTE ──
        const svg = card.querySelector("svg title");
        if (svg) {
            r.note = svg.textContent.trim().split(" ")[0];
        }

        if (r.note === "N/A") {
            const els = card.querySelectorAll("[aria-label]");
            for (const el of els) {
                const txt = el.getAttribute("aria-label") || "";
                if (txt.includes("sur 5")) {
                    r.note = txt.split(" ")[0];
                    break;
                }
            }
        }

        // ── COMMENTAIRE ──
        const sels = [
            'span[data-automation="reviewBody"]',
            'span.JguWG',
            'span.yCeTE',
            'span.pZUbB',
            'div[class*="reviewBody"] span'
        ];

        for (const s of sels) {
            const el = card.querySelector(s);
            if (el) {
                const txt = el.textContent.trim();
                if (txt.length > 30) {
                    r.commentaire = txt;
                    break;
                }
            }
        }

        if (r.commentaire !== "N/A" && r.note !== "N/A") {
            results.push(r);
        }
    });

    return results;
    """
    reviews = driver.execute_script(js) or []

    # Ajouter numéro de page et numéro global
    for i, r in enumerate(reviews):
        r["page"]   = page_num
        r["numero"] = (page_num - 1) * 10 + i + 1

    return reviews


# ─────────────────────────────────────────────
# PAGE SUIVANTE
# ─────────────────────────────────────────────
def next_page(driver):
    try:
        selectors = [
            "//a[contains(@aria-label,'suivant')]",
            "//a[contains(@aria-label,'Next')]",
            "//a[contains(@aria-label,'next')]",
            "//a[contains(@data-smoke-attr,'pagination-next')]",
            "//span[contains(text(),'Suivant')]/parent::a",
            "//span[contains(text(),'Next')]/parent::a",
        ]

        btn = None
        for selector in selectors:
            try:
                btn = driver.find_element(By.XPATH, selector)
                if btn:
                    break
            except:
                continue

        if btn is None:
            print("❌ Bouton suivant introuvable.")
            return False

        driver.execute_script("arguments[0].scrollIntoView();", btn)
        time.sleep(1)
        driver.execute_script("arguments[0].click();", btn)
        time.sleep(random.uniform(4, 7))
        return True

    except Exception as e:
        print(f"❌ Erreur navigation : {e}")
        return False


# ─────────────────────────────────────────────
# SAUVEGARDE + GRAPHIQUES
# ─────────────────────────────────────────────
def save(reviews):
    df = pd.DataFrame(reviews)
    df = df.dropna()

    # Trier par numéro pour garder l'ordre
    df = df.sort_values(by="numero").reset_index(drop=True)

    # Réorganiser les colonnes
    df = df[["numero", "page", "hotel", "note", "commentaire"]]

    # Convertir les notes en numérique
    df["note"] = pd.to_numeric(df["note"], errors="coerce")

    # ── CSV ──
    file_csv = "hilton_yaounde_reviews.csv"
    df.to_csv(file_csv, index=False, encoding="utf-8-sig")

    # ── GRAPHIQUE BARRES ──
    plt.figure(figsize=(8, 5))
    df["note"].value_counts().sort_index().plot(kind="bar", color="steelblue", edgecolor="white")
    plt.title("Distribution des notes - Hilton Yaoundé")
    plt.xlabel("Note")
    plt.ylabel("Nombre d'avis")
    plt.tight_layout()
    file_png = "notes_hilton.png"
    plt.savefig(file_png)
    plt.show()

    # ── STATISTIQUES ──
    print("\n📊 STATISTIQUES")
    print(f"  Nombre d'avis     : {len(df)}")
    print(f"  Moyenne           : {df['note'].mean():.2f} / 5")
    print(f"  Écart-type        : {df['note'].std():.2f}")
    print(f"  Note minimum      : {df['note'].min():.0f}")
    print(f"  Note maximum      : {df['note'].max():.0f}")
    print(f"  Médiane           : {df['note'].median():.1f}")

    print("\n💾 FICHIERS GÉNÉRÉS")
    print(f"  - {file_csv}")
    print(f"  - {file_png}")


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────
def main():
    driver = create_driver()
    driver.get(URL)

    print("⏳ Chargement de la page Hilton Yaoundé...")
    time.sleep(15)

    all_reviews       = []
    seen_commentaires = set()
    page              = 1

    while len(all_reviews) < MAX_REVIEWS:

        print(f"\n📄 Page {page} | Total collecté : {len(all_reviews)} avis")

        try:
            WebDriverWait(driver, 15).until(
                EC.presence_of_all_elements_located(
                    (By.CSS_SELECTOR, "div[data-test-target='HR_CC_CARD']")
                )
            )
        except:
            print("⚠️ Timeout - tentative quand même...")

        new_reviews = extract_reviews(driver, page)
        print(f"   → {len(new_reviews)} avis trouvés sur cette page")

        avant = len(all_reviews)
        for r in new_reviews:
            if r["commentaire"] not in seen_commentaires:
                seen_commentaires.add(r["commentaire"])
                all_reviews.append(r)

        apres = len(all_reviews)
        print(f"   → {apres - avant} nouveaux avis ajoutés")

        if len(all_reviews) >= MAX_REVIEWS:
            break

        if apres == avant:
            print("⚠️ Aucun nouvel avis trouvé, arrêt.")
            break

        if not next_page(driver):
            print("📌 Fin des pages disponibles.")
            break

        page += 1

    driver.quit()

    print(f"\n✅ Total final collecté : {len(all_reviews)} avis")
    save(all_reviews[:MAX_REVIEWS])
    print("\n🎉 SCRAPING HILTON TERMINÉ ! Lance maintenant : streamlit run app_complet.py")


# ─────────────────────────────────────────────
if __name__ == "__main__":
    main()