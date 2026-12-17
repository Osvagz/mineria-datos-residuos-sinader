import pandas as pd
import os
import re

folder = 'Documentos principales'
output_path = os.path.join(folder, 'generacion_municipal_residuos_consolidado.csv')

# Encoding clean up dictionary for common Spanish characters and regional errors
clean_text_map = {
    # Base encoding glitches
    r'aï¿½o': 'año',
    r'Eliminaciï¿½n': 'Eliminación',
    r'Disposiciï¿½n': 'Disposición',
    r'construcciï¿½n': 'construcción',
    r'demoliciï¿½n': 'demolición',
    r'cï¿½digos': 'códigos',
    r'papel y cartï¿½n': 'papel y cartón',
    r'plï¿½stico': 'plástico',
    r'Valorizaciï¿½n': 'Valorización',
    r'Recepciï¿½n': 'Recepción',
    r'reutilizaciï¿½n': 'reutilización',
    
    # Missing accent/spelling glitches
    r'\bao\b': 'año',
    r'Eliminacin': 'Eliminación',
    r'Disposicin': 'Disposición',
    r'construccin': 'construcción',
    r'demolicin': 'demolición',
    r'cdigos': 'códigos',
    r'papel y cartn': 'papel y cartón',
    r'plstico': 'plástico',
    r'Valorizacin': 'Valorización',
    r'Recepcin': 'Recepción',
    r'reutilizacin': 'reutilización',
    r'Recoleccin': 'Recolección',
    
    # Question mark glitches from the source Excel/CSVs
    r'Metropolitana\?+\sde\?+\sSantiago': 'Metropolitana de Santiago',
    r'\?+uble': 'Ñuble',
    r'Araucan\?+a': 'Araucanía',
    r'Valpara\?+so': 'Valparaíso',
    r'Tarapac\?+': 'Tarapacá',
    r'Los\?+\sLagos': 'Los Lagos',
    r'Los\sR\?+os': 'Los Ríos',
    r'Biob\?+o': 'Biobío',
    r'Ays\?+n': 'Aysén',

    
    # Treatment and declaration questions marks
    r'Eliminaci\?+n': 'Eliminación',
    r'Valorizaci\?+n': 'Valorización',
    r'Recolecci\?+n': 'Recolección',
    r'Recepci\?+n': 'Recepción',
    r'Declaraci\?+n': 'Declaración',
    r'Estimaci\?+n': 'Estimación',
}

def clean_text_glitches(text):
    if not isinstance(text, str):
        return text
    # Replace non-breaking spaces and double spaces
    text = text.replace('\xa0', ' ').replace('\u00a0', ' ')
    text = re.sub(r'\s+', ' ', text).strip()
    
    # Replace common encoding glitches
    for pattern, replacement in clean_text_map.items():
        text = re.sub(pattern, replacement, text, flags=re.IGNORECASE)
    return text

def parse_ler(ler_val):
    if not isinstance(ler_val, str):
        return None, None
    ler_val = clean_text_glitches(ler_val)
    if '|' in ler_val:
        parts = ler_val.split('|')
        code = parts[0].strip()
        desc = parts[1].strip()
        return code, desc
    else:
        # Check if it looks like a code (e.g., '20 03 01')
        val = ler_val.strip()
        if re.match(r'^\d{2}\s\d{2}\s\d{2}$', val) or re.match(r'^\d{6}$', val):
            return val, None
        else:
            return None, val

processed_dfs = []

# List of files
files = {
    '2020': 'gm-sinader-2020-ckan.csv',
    '2021': 'gm-sinader-2021-ckan.csv',
    '2022': 'gm-sinader-2022-ckan.csv',
    '2023': 'gm-sinader-2023-ckan.csv',
    '2024': 'gm-sinader-2024-ckan.xlsx'
}

for year, filename in files.items():
    path = os.path.join(folder, filename)
    print(f"\nProcessing {year}...")
    
    # Load
    if filename.endswith('.csv'):
        with open(path, 'r', encoding='utf-8-sig') as f:
            first_line = f.readline()
            sep = ';' if ';' in first_line else ','
        df = pd.read_csv(path, sep=sep, encoding='utf-8-sig')
    else:
        df = pd.read_excel(path)

        
    # Standardize column names
    df.columns = [c.strip().replace('﻿', '') for c in df.columns]
    
    # Standardize specific columns
    df.rename(columns={
        'año': 'año_original', 'ao': 'año_original', 'ao': 'año_original', 'a\xef\xbf\xbd\xef\xbf\xbd': 'año_original',
        'rut': 'rut_razon_social',
        'tipo_dato': 'tipo_declaracion'
    }, inplace=True)
    
    # Standardize year
    df['año'] = int(year)
    
    # Month
    if 'mes' in df.columns:
        df['mes'] = df['mes'].fillna(0).astype(int)
    else:
        df['mes'] = pd.NA
        
    # Standardize base variables
    cols_to_extract = {
        'año': 'año',
        'mes': 'mes',
        'id_vu': 'id_vu',
        'nombre_establecimiento': 'nombre_establecimiento',
        'razon_social': 'razon_social',
        'rut_razon_social': 'rut_razon_social',
        'rol_establecimiento': 'rol_establecimiento',
        'ciiu4': 'ciiu4',
        'ciiu6': 'ciiu6',
        'region': 'region',
        'provincia': 'provincia',
        'comuna': 'comuna',
        'latitud': 'latitud',
        'longitud': 'longitud',
        'cantidad_toneladas': 'cantidad_toneladas'
    }
    
    # Extract existing columns
    extracted = pd.DataFrame()
    for source_col, target_col in cols_to_extract.items():
        if source_col in df.columns:
            extracted[target_col] = df[source_col]
        else:
            extracted[target_col] = pd.NA
            
    # Parse LER
    ler_codes = []
    ler_descs = []
    
    if year in ['2020', '2021', '2022']:
        # We have ler_codigo and nombre_ler
        for idx, row in df.iterrows():
            code = str(row['ler_codigo']).strip() if 'ler_codigo' in df.columns and pd.notnull(row['ler_codigo']) else None
            desc = str(row['nombre_ler']).strip() if 'nombre_ler' in df.columns and pd.notnull(row['nombre_ler']) else None
            ler_codes.append(code)
            ler_descs.append(desc)
    elif year == '2023':
        # We have nombre_ler which contains 'code | description'
        for val in df['nombre_ler']:
            code, desc = parse_ler(val)
            ler_codes.append(code)
            ler_descs.append(desc)
    elif year == '2024':
        # We have LER which contains 'code | description'
        for val in df['LER']:
            code, desc = parse_ler(val)
            ler_codes.append(code)
            ler_descs.append(desc)
            
    extracted['ler_codigo'] = ler_codes
    extracted['ler_descripcion'] = ler_descs
    
    # Parse Treatment
    cat_t = []
    spec_t = []
    
    if year in ['2020', '2021']:
        # We only have tratamiento_nivel_3 (which contains values like Relleno sanitario, Valorización, etc.)
        for val in df['tratamiento_nivel_3']:
            val_clean = clean_text_glitches(val)
            if pd.isnull(val_clean):
                cat_t.append(None)
                spec_t.append(None)
            elif val_clean in ['Valorización', 'Reciclaje de vidrio']:
                cat_t.append('Valorización')
                spec_t.append(val_clean)
            elif val_clean in ['Eliminación', 'Relleno sanitario', 'Disposición final', 'Vertedero', 'Depósito de Seguridad']:
                cat_t.append('Eliminación')
                spec_t.append(val_clean)
            elif val_clean == 'Recolección':
                cat_t.append('Recolección')
                spec_t.append(val_clean)
            else:
                cat_t.append('Otros')
                spec_t.append(val_clean)
    elif year in ['2022', '2023']:
        # We have tratamiento_nivel_1 (category) and tratamiento_nivel_3 (specific)
        for cat, spec in zip(df['tratamiento_nivel_1'], df['tratamiento_nivel_3']):
            cat_t.append(clean_text_glitches(cat))
            spec_t.append(clean_text_glitches(spec))
    elif year == '2024':
        # We have tratamiento_n1_name (category) and tratamiento_n2_name (specific)
        for cat, spec in zip(df['tratamiento_n1_name'], df['tratamiento_n2_name']):
            cat_t.append(clean_text_glitches(cat))
            spec_t.append(clean_text_glitches(spec))
            
    extracted['tratamiento_categoria'] = cat_t
    extracted['tratamiento_especifico'] = spec_t
    
    # Declaration Type
    if 'tipo_declaracion' in df.columns:
        extracted['tipo_declaracion'] = df['tipo_declaracion'].apply(clean_text_glitches)
    else:
        extracted['tipo_declaracion'] = pd.NA
        
    # Clean up all text columns in extracted dataframe
    for col in extracted.select_dtypes(include=['object', 'string']).columns:
        extracted[col] = extracted[col].apply(clean_text_glitches)
        
    print(f"Extraction successful: {extracted.shape[0]} rows, {extracted.shape[1]} columns")
    processed_dfs.append(extracted)

# Merge all
print("\nMerging all datasets...")
merged_df = pd.concat(processed_dfs, ignore_index=True)

# Standardize column values
merged_df['region'] = merged_df['region'].apply(clean_text_glitches)
merged_df['comuna'] = merged_df['comuna'].apply(clean_text_glitches)

def standardize_declaracion(val):
    if pd.isnull(val):
        return val
    val_str = str(val).lower()
    if 'declar' in val_str:
        return 'Declaración'
    if 'estim' in val_str:
        return 'Estimación'
    return val

merged_df['tipo_declaracion'] = merged_df['tipo_declaracion'].apply(standardize_declaracion)


print(f"Merged Dataset Shape: {merged_df.shape}")

# Save CSV
merged_df.to_csv(output_path, index=False, encoding='utf-8-sig')
print(f"Consolidated CSV file saved successfully to: {output_path}")

# Save Excel
excel_output_path = output_path.replace('.csv', '.xlsx')
merged_df.to_excel(excel_output_path, index=False)
print(f"Consolidated Excel file saved successfully to: {excel_output_path}")


# Summary Stats
print("\n--- Summary Statistics ---")
print("Total rows by Year:")
print(merged_df['año'].value_counts().sort_index())
print("\nMissing values per column:")
print(merged_df.isnull().sum())
for col in ['region', 'tratamiento_categoria', 'tipo_declaracion']:
    vals = list(merged_df[col].dropna().unique()[:8])
    vals_clean = [str(v).encode('ascii', errors='replace').decode('ascii') for v in vals]
    print(f"{col}: {vals_clean}")

