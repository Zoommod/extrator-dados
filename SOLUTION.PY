"""
Premissas e decisões que tomei para extrair os dados:

1. CNPJ: Reparei que o texto "CPF ou CNPJ do Depositante:" pode vir meio bagunçado
   no HTML. Para não ter erro, usei Expressões Regulares (Regex) direto no texto 
   do arquivo para puxar apenas os números que estão entre aspas simples ('').

2. RESULTADO: 
   - Se a página tiver o texto "- Nenhum resultado foi encontrado", eu defino o resultado como 0.
   - Caso contrário, procuro por "Foram encontrados X processos" e extraio só o número "X" também usando Regex.

3. TABELA DE PATENTES: Olhando o código das páginas, vi que os resultados reais 
   ficam na tag <tbody id="tituloContext" class="Context">. Então o script itera 
   pelas linhas (<tr>) e pega o texto limpo de cada coluna (<td>).

4. DETALHES IMPORTANTES: 
   - Coloquei alguns blocos try/except pra não quebrar a execução se alguma aba vier vazia ou der erro.
   - Usei o encoding 'latin-1' pra abrir os arquivos. Tentei com utf-8 primeiro, mas como são páginas antigas do INPI, os acentos quebravam.
"""

import os
import re
from bs4 import BeautifulSoup

def extract_cnpj(text):
    
    match = re.search(r"CPF ou CNPJ do Depositante:\s*'(\d+)'", text, re.IGNORECASE)
    return match.group(1) if match else "-"

def extract_resultado(text):
    
    if "- Nenhum resultado foi encontrado" in text:
        return 0
    
    match = re.search(r"Foram encontrados\s*(\d+)\s*processos", text, re.IGNORECASE)
    return int(match.group(1)) if match else 0

def clean_text(element):
    
    if not element:
        return "-"
    return element.get_text(separator=" ", strip=True)

def parse_html_file(filepath):
    
    filename = os.path.basename(filepath)
    
    try:
        
        with open(filepath, 'r', encoding='latin-1') as file:
            content = file.read()
    except Exception as e:
        print(f"Erro ao ler arquivo {filename}: {e}")
        return []

    soup = BeautifulSoup(content, 'html.parser')
    page_text = soup.get_text(separator=' ', strip=True)
    
    
    cnpj = extract_cnpj(content)
    resultado = extract_resultado(page_text)
    
    extracted_data = []

    
    if resultado > 0:
        tbody = soup.find('tbody', id='tituloContext', class_='Context')
        if tbody:
            rows = tbody.find_all('tr')
            for row in rows:
                cols = row.find_all('td')
                if len(cols) >= 4:
                    pedido = clean_text(cols[0].find('a') if cols[0].find('a') else cols[0])
                    data_deposito = clean_text(cols[1])
                    titulo = clean_text(cols[2])
                    ipc = clean_text(cols[3])
                    
                    extracted_data.append({
                        "arquivo": filename,
                        "cnpj": cnpj,
                        "resultado": resultado,
                        "pedido": pedido,
                        "data_deposito": data_deposito,
                        "titulo": titulo if titulo else "-",
                        "ipc": ipc
                    })
    
    
    if not extracted_data:
         extracted_data.append({
            "arquivo": filename,
            "cnpj": cnpj,
            "resultado": 0,
            "pedido": "-",
            "data_deposito": "-",
            "titulo": "-",
            "ipc": "-"
        })
         
    return extracted_data

def generate_html_report(data, output_file="PATENTES.HTML"):
    
    html_template = """<!DOCTYPE html>
<html lang="pt-br">
<head>
    <meta charset="UTF-8">
    <title>Relatório de Patentes</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        table { border-collapse: collapse; width: 100%; font-size: 14px; }
        th, td { border: 1px solid #dddddd; text-align: left; padding: 8px; }
        th { background-color: #4CAF50; color: white; }
        tr:nth-child(even) { background-color: #f2f2f2; }
        tr:hover {background-color: #ddd;}
    </style>
</head>
<body>
    <h2>Relatório Consolidado de Patentes</h2>
    <table>
        <thead>
            <tr>
                <th>Arquivo</th>
                <th>CNPJ</th>
                <th>RESULTADO</th>
                <th>NÚMERO DO PEDIDO</th>
                <th>Data do Depósito</th>
                <th>Título</th>
                <th>IPC</th>
            </tr>
        </thead>
        <tbody>
            {table_rows}
        </tbody>
    </table>
</body>
</html>
"""
    rows_html = ""
    for entry in data:
        rows_html += f"""
            <tr>
                <td>{entry['arquivo']}</td>
                <td>{entry['cnpj']}</td>
                <td>{entry['resultado']}</td>
                <td>{entry['pedido']}</td>
                <td>{entry['data_deposito']}</td>
                <td>{entry['titulo']}</td>
                <td>{entry['ipc']}</td>
            </tr>"""

    final_html = html_template.replace("{table_rows}", rows_html)
    
    try:
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(final_html)
        print(f"Sucesso! Relatório gerado em: {output_file}")
    except Exception as e:
        print(f"Erro ao salvar arquivo de saída: {e}")

def main():
    directory = "PATENTES"
    if not os.path.exists(directory) or not os.path.isdir(directory):
        print(f"Erro: O diretório '{directory}' não foi encontrado.")
        return

    all_data = []
    
    
    for file_name in sorted(os.listdir(directory)):
        if file_name.lower().endswith('.html'):
            filepath = os.path.join(directory, file_name)
            data = parse_html_file(filepath)
            all_data.extend(data)
            
    if all_data:
        generate_html_report(all_data)
    else:
        print("Nenhum dado válido extraído dos arquivos HTML.")

if __name__ == "__main__":
    main()