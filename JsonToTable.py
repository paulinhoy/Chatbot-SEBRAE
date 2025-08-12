import re
import json
import pandas as pd
from pathlib import Path

src_path = 'data/portfolioSebraeMG.json'   # ajuste o caminho se necessário

# 1) Ler arquivo bruto (formato Mongo shell)
txt = Path(src_path).read_text(encoding='utf-8')

# Remover possíveis marcadores não-JSON como "[..]" (se existirem)
txt = txt.replace('[..]', '')

# 2) Converter tipos Mongo shell -> JSON válido
txt = re.sub(r'ObjectId\("([0-9a-fA-F]{24})"\)', r'"\1"', txt)
txt = re.sub(r'ISODate\("([^"]+)"\)', r'"\1"', txt)
txt = re.sub(r'NumberInt\(([-]?\d+)\)', r'\1', txt)
txt = re.sub(r'NumberLong\(([-]?\d+)\)', r'\1', txt)
txt = re.sub(r'NumberDecimal\("([^"]+)"\)', r'\1', txt)

# 3) Se houver vários objetos top-level, inserir vírgula entre eles
txt_strip = txt.strip()
txt = re.sub(r'}\s*{', r'},{', txt_strip)

# 4) Garantir que o conteúdo é um array JSON
if not txt_strip.startswith('['):
    txt = '[' + txt + ']'

# 5) Remover vírgulas finais antes de fechar } ou ] (se ocorrer)
txt = re.sub(r',\s*([}\]])', r'\1', txt)

# 6) Parsear como JSON
docs = json.loads(txt)

# Helper para extrair um único preco_venda (pega o primeiro numérico encontrado)
def extrai_preco_venda(doc):
    arr = doc.get('preco_venda') or []
    for it in arr:
        v = (it or {}).get('preco_venda')
        # Se vier string numérica, converte
        if isinstance(v, str):
            v_str = v.strip().replace('.', '').replace(',', '')
            if v_str.lstrip('-').isdigit():
                try:
                    return int(v_str)
                except ValueError:
                    try:
                        return float(v_str)
                    except ValueError:
                        pass
            return v  # devolve string se não der pra converter
        if isinstance(v, (int, float)):
            return v
    return None

# 7) Montar a tabela somente com as colunas solicitadas
colunas = [
    'nome_produto', 'tipo_produto', 'classificacao', 'portfolio', 'desafio',
    'instrumento', 'modalidade', 'macromomento', 'micromomento', 'unidade',
    'gestor', 'ano_ultima_atualizacao', 'preco_venda', 'o_que_e', 'para_quem_e',
    'programa_resumido', 'o_que_o_participante_vai_aprender', 'agenda_recomendada',
    'aplicado_por', 'carga_horaria_obs', 'emite_certificado', 'para_quem_nao_e',
    'custo_materiais_fixo_turma', 'custo_materiais_participante',
    'participantes_minimo_maximo', 'autoria', 'tipo_de_atendimento'#, 'descricao'
]

linhas = []
for d in docs:
    linha = {
        'nome_produto': d.get('nome_produto'),
        'tipo_produto': d.get('tipo_produto'),
        'classificacao': d.get('classificacao'),
        'portfolio': d.get('portfolio'),
        'desafio': d.get('desafio'),
        'instrumento': d.get('instrumento'),
        'modalidade': d.get('modalidade'),
        'macromomento': d.get('macromomento'),
        'micromomento': d.get('micromomento'),
        'unidade': d.get('unidade'),
        'gestor': d.get('gestor'),
        'ano_ultima_atualizacao': d.get('ano_ultima_atualizacao'),
        'preco_venda': extrai_preco_venda(d),
        'o_que_e': d.get('o_que_e'),
        'para_quem_e': d.get('para_quem_e'),
        'programa_resumido': d.get('programa_resumido'),
        'o_que_o_participante_vai_aprender': d.get('o_que_o_participante_vai_aprender'),
        'agenda_recomendada': d.get('agenda_recomendada'),
        'aplicado_por': d.get('aplicado_por'),
        'carga_horaria_obs': d.get('carga_horaria_obs'),
        'emite_certificado': d.get('emite_certificado'),
        'para_quem_nao_e': d.get('para_quem_nao_e'),
        'custo_materiais_fixo_turma': d.get('custo_materiais_fixo_turma'),
        'custo_materiais_participante': d.get('custo_materiais_participante'),
        'participantes_minimo_maximo': d.get('participantes_minimo_maximo'),
        'autoria': d.get('autoria'),
        'tipo_de_atendimento': d.get('tipo_de_atendimento'),
#        'descricao': d.get('descricao'),
    }
    linhas.append(linha)

df = pd.DataFrame(linhas, columns=colunas)

# Visualizar amostra
print(f'Linhas: {len(df)}, Colunas: {len(df.columns)}')
print(df.head(3))

print(df.columns)

df.to_csv('data/tabelajson.csv',index=False)
# 8) (Opcional) Exportar para CSV compatível com Excel
# out_path = 'out/produtos_tabela.csv'
# Path('out').mkdir(exist_ok=True)
# df.to_csv(out_path, index=False, encoding='utf-8-sig')
# print(f'CSV exportado em: {out_path}')