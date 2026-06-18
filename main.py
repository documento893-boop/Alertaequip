import json

# carregar dados
try:
    with open("equipamentos.json", "r") as f:
        equipamentos = json.load(f)
except:
    equipamentos = []

# salvar dados
def salvar():
    with open("equipamentos.json", "w") as f:
        json.dump(equipamentos, f, indent=4)

# cadastrar
def cadastrar():
    nome = input("Nome: ")
    tag = input("TAG: ")

    for e in equipamentos:
        if e["nome"] == nome or e["tag"] == tag:
            print("⚠ Já existe esse equipamento!")
            return

    equipamentos.append({"nome": nome, "tag": tag})
    salvar()
    print("✔ Salvo!")

# listar
def listar():
    print("\n--- LISTA ---")

    if len(equipamentos) == 0:
        print("Nenhum equipamento cadastrado.")
        return

    for e in equipamentos:
        print(f"{e['nome']} - {e['tag']}")

# apagar
def apagar():
    nome = input("Nome ou TAG para apagar: ")

    for e in equipamentos:
        if e["nome"] == nome or e["tag"] == nome:
            equipamentos.remove(e)
            salvar()
            print("✔ Apagado!")
            return

    print("❌ Não encontrado")

# editar
def editar():
    nome = input("Nome ou TAG: ")

    for e in equipamentos:
        if e["nome"] == nome or e["tag"] == nome:
            print(f"Atual: {e}")

            novo_nome = input("Novo nome (Enter mantém): ")
            nova_tag = input("Nova TAG (Enter mantém): ")

            if novo_nome:
                e["nome"] = novo_nome
            if nova_tag:
                e["tag"] = nova_tag

            salvar()
            print("✔ Editado!")
            return

    print("❌ Não encontrado")

# menu
while True:
    print("\n--- MENU ---")
    print("1 - Cadastrar equipamento")
    print("2 - Listar equipamentos")
    print("3 - Sair")
    print("4 - Apagar equipamento")
    print("5 - Editar equipamento")

    opcao = input("Escolha uma opção: ")

    if opcao == "1":
        cadastrar()

    elif opcao == "2":
        listar()

    elif opcao == "3":
        print("Saindo...")
        break

    elif opcao == "4":
        apagar()

    elif opcao == "5":
        editar()

    else:
        print("Opção inválida")