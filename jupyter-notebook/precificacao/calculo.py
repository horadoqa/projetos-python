
# ==================================
# SISTEMA DE PRECIFICAÇÃO
# ==================================

# Valores de entrada
valor_compra = 5.00
valor_venda = 15.00

# Cálculos
lucro_bruto = valor_venda - valor_compra

margem_lucro = (lucro_bruto / valor_venda) * 100

markup = (lucro_bruto / valor_compra) * 100

# Exibição dos resultados
print("===== RESULTADO DA PRECIFICAÇÃO =====")
print(f"Valor de Compra: R$ {valor_compra:.2f}")
print(f"Valor de Venda:  R$ {valor_venda:.2f}")
print("-------------------------------------")
print(f"Lucro Bruto:     R$ {lucro_bruto:.2f}")
print(f"Margem de Lucro: {margem_lucro:.2f}%")
print(f"Markup:          {markup:.2f}%")
