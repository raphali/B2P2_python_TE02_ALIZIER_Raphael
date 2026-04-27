import pandas as pd
import requests
import json
import csv

#Ex2
def get_json(url, limit=250, page=1):
    full_url = f"{url.rstrip('/')}/products.json"
    params = {'limit': limit, 'page': page}
    
    try:
        response = requests.get(full_url, params=params, timeout=10)
        response.raise_for_status()
        return response.json()
    
    except requests.exceptions.HTTPError as errh:
        print(f"Erreur http : {errh}")
    except requests.exceptions.ConnectionError as errc:
        print(f"Connexion impossible : {errc}")
    except requests.exceptions.Timeout as errt:
        print(f"Délai dépassé : {errt}")
    except requests.exceptions.RequestException as err:
        print(f"Erreur : {err}")
    
    return None

#Ex3
def json_to_df(data_json):
    if data_json and 'products' in data_json:
        return pd.DataFrame(data_json['products'])
    return pd.DataFrame()

#Ex4
def get_products(url):
    page = 1
    all_products_dfs = []
    
    while True:
        print(f"Récupération de la page {page}...")
        data = get_json(url, page=page)
        
        if not data or not data.get('products'):
            break
            
        df_temp = json_to_df(data)
        all_products_dfs.append(df_temp)
        page += 1
        
    if all_products_dfs:
        df_products = pd.concat(all_products_dfs, ignore_index=True)
        return df_products
    return pd.DataFrame()

#Ex5
def get_variants(df_products):
    rows = []
    
    for _, product in df_products.iterrows():
        for variant in product['variants']:
            image_src = ""
            if product['images']:
                image_src = product['images'][0]['src']

            data = {
                'ID': variant['id'],
                'Type': 'variable' if len(product['variants']) > 1 else 'simple',
                'UGS (SKU)': variant['sku'],
                'Nom': f"{product['title']} - {variant['title']}" if len(product['variants']) > 1 else product['title'],
                'Publié': 1,
                'Description courte': product['body_html'],
                'Tarif régulier': variant['price'],
                'Stock': variant['inventory_quantity'] if 'inventory_quantity' in variant else 0,
                'Poids (kg)': variant['grams'] / 1000 if variant['grams'] else 0,
                'Images': image_src,
                'UGS du parent': product['id'] if len(product['variants']) > 1 else ""
            }
            rows.append(data)
            
    return pd.DataFrame(rows)

#Ex6
def get_csv(df_variants, filename="export_projet_woocommerce.csv"):
    try:
        df_variants.to_csv(filename, index=False, encoding='utf-8', sep=',')
        print(f"Fichier '{filename}' généré avec succès !")
    except Exception as e:
        print(f"Erreur lors de la génération du CSV : {e}")


#Ex7
if __name__ == "__main__":
    # https://caviar-castillonne.com
    user_url = input("Veuillez saisir l'URL du site Shopify (ex: https://nom-du-site.com) : ")

    print("Début de l'extraction...")
    df_products = get_products(user_url)

    if not df_products.empty:
        df_variants = get_variants(df_products)
        
        get_csv(df_variants)
    else:
        print("Aucune donnée récupérée.")

