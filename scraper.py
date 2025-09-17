from tokopaedi import search, SearchFilters
import json
import csv
import os

# Meminta input dari terminal untuk parameter pencarian
keyword = input("Masukkan kata kunci pencarian: ")
pmin = int(input("Masukkan harga minimum: "))
pmax = int(input("Masukkan harga maksimum: "))
rt = float(input("Masukkan rating minimum: "))

filters = SearchFilters(
    bebas_ongkir_extra=True,
    pmin=pmin,
    pmax=pmax,
    rt=rt
)

results = search(keyword, max_result=10, debug=True, filters=filters)
results.enrich_details(debug=True)
results.enrich_reviews(max_result=50, debug=True)

# Pastikan folder output ada
os.makedirs('output', exist_ok=True)

# Simpan ke JSON
json_path = f'output/data-{keyword}.json'
with open(json_path, 'w', encoding='utf-8') as f:
    f.write(json.dumps(results.json(), indent=4, ensure_ascii=False))

# Simpan ke CSV
csv_path = f'output/data-{keyword}.csv'
products = results.json()
if isinstance(products, dict) and "products" in products:
    products = products["products"]

# Fieldnames sesuai permintaan
fieldnames = [
    "name", "price", "location", "rating", "sold", "details_link"
]

def get_price(prod):
    # Gunakan price_text jika ada, fallback ke price
    if "price_text" in prod and prod["price_text"]:
        return prod["price_text"]
    elif "price" in prod and prod["price"]:
        # Format ke rupiah jika integer
        try:
            return f"Rp{int(prod['price']):,}".replace(",", ".")
        except Exception:
            return prod["price"]
    return ""

def get_location(prod):
    # Coba ambil dari prod['shop']['city'] jika ada, fallback ke prod['location']
    if "shop" in prod and isinstance(prod["shop"], dict) and "city" in prod["shop"]:
        return prod["shop"]["city"]
    elif "location" in prod:
        return prod["location"]
    return ""

def get_sold(prod):
    # Coba ambil dari sold_count, sold, atau string lain
    if "sold_count" in prod and prod["sold_count"] is not None:
        # Format seperti "Terjual 2 rb+" jika > 1000
        sold = prod["sold_count"]
        if sold >= 1000:
            if sold % 1000 == 0:
                return f"Terjual {sold//1000} rb+"
            else:
                return f"Terjual {sold/1000:.1f} rb+"
        elif sold > 0:
            return f"Terjual {sold}"
        else:
            return ""
    elif "sold" in prod and prod["sold"]:
        return prod["sold"]
    return ""

def get_details_link(prod):
    # Coba ambil dari url
    if "url" in prod:
        return prod["url"]
    return ""

if products and isinstance(products, list):
    with open(csv_path, 'w', newline='', encoding='utf-8') as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        for prod in products:
            row = {
                "name": prod.get("product_name") or prod.get("name", ""),
                "price": get_price(prod),
                "location": get_location(prod),
                "rating": prod.get("rating", ""),
                "sold": get_sold(prod),
                "details_link": get_details_link(prod)
            }
            writer.writerow(row)

print(f"Data berhasil disimpan ke {json_path} dan {csv_path}")