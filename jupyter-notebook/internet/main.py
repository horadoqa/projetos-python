
import speedtest
import csv
import time
import socket
import matplotlib.pyplot as plt
import os
import shutil

from datetime import datetime

ARQUIVO_CSV = "speedtest_results.csv"
ARQUIVO_BACKUP = "speedtest_results_backup.csv"
ARQUIVO_GRAFICO = "speedtest_graph.png"

INTERVALO = 60

CABECALHO = [
    "Data/Hora",
    "Download (Mbps)",
    "Upload (Mbps)",
    "Ping (ms)",
    "Status"
]


# Verifica conexão com a internet
def verificar_internet():
    try:
        socket.create_connection(("1.1.1.1", 53), timeout=5)
        return True
    except OSError:
        return False


# Verifica e prepara o CSV
def preparar_csv():

    if os.path.exists(ARQUIVO_CSV):

        with open(
            ARQUIVO_CSV,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as arquivo:

            reader = csv.reader(arquivo)
            cabecalho = next(reader, [])

        if cabecalho != CABECALHO:

            print("CSV antigo ou incompatível detectado.")

            # Preserva o arquivo antigo
            shutil.copy2(
                ARQUIVO_CSV,
                ARQUIVO_BACKUP
            )

            print("Backup criado:", ARQUIVO_BACKUP)

            # Lê os dados antigos, se possível
            dados_antigos = []

            with open(
                ARQUIVO_CSV,
                "r",
                newline="",
                encoding="utf-8-sig"
            ) as arquivo:

                reader = csv.DictReader(arquivo)

                for linha in reader:

                    dados_antigos.append([
                        linha.get("Data/Hora", ""),
                        linha.get("Download (Mbps)", "0"),
                        linha.get("Upload (Mbps)", "0"),
                        linha.get("Ping (ms)", "0"),
                        linha.get("Status", "ONLINE")
                    ])

            # Recria o CSV com o cabeçalho correto
            with open(
                ARQUIVO_CSV,
                "w",
                newline="",
                encoding="utf-8"
            ) as arquivo:

                writer = csv.writer(arquivo)

                writer.writerow(CABECALHO)
                writer.writerows(dados_antigos)

            print("CSV atualizado com sucesso!")

    else:

        with open(
            ARQUIVO_CSV,
            "w",
            newline="",
            encoding="utf-8"
        ) as arquivo:

            writer = csv.writer(arquivo)
            writer.writerow(CABECALHO)

        print("Novo arquivo CSV criado.")


# Registra os resultados
def registrar_resultado(hora, download, upload, ping, status):

    with open(
        ARQUIVO_CSV,
        "a",
        newline="",
        encoding="utf-8"
    ) as arquivo:

        writer = csv.writer(arquivo)

        writer.writerow([
            hora,
            download,
            upload,
            ping,
            status
        ])


# Gera os gráficos
def gerar_grafico():

    print("\nGerando gráfico...")

    try:

        horarios = []
        downloads = []
        uploads = []
        pings = []
        status_list = []

        with open(
            ARQUIVO_CSV,
            "r",
            newline="",
            encoding="utf-8-sig"
        ) as arquivo:

            reader = csv.DictReader(arquivo)

            for linha in reader:

                if not linha.get("Data/Hora"):
                    continue

                horarios.append(
                    datetime.strptime(
                        linha["Data/Hora"],
                        "%Y-%m-%d %H:%M:%S"
                    )
                )

                downloads.append(
                    float(linha.get("Download (Mbps)") or 0)
                )

                uploads.append(
                    float(linha.get("Upload (Mbps)") or 0)
                )

                pings.append(
                    float(linha.get("Ping (ms)") or 0)
                )

                status_list.append(
                    linha.get("Status", "ONLINE")
                )

        if not horarios:

            print("Não existem dados para gerar o gráfico.")
            return

        fig, axes = plt.subplots(
            4,
            1,
            figsize=(14, 12)
        )

        # Download
        axes[0].plot(
            horarios,
            downloads,
            color="blue",
            marker="o"
        )

        axes[0].set_title("Download (Mbps)")
        axes[0].set_ylabel("Mbps")
        axes[0].grid(True)

        # Upload
        axes[1].plot(
            horarios,
            uploads,
            color="green",
            marker="o"
        )

        axes[1].set_title("Upload (Mbps)")
        axes[1].set_ylabel("Mbps")
        axes[1].grid(True)

        # Ping
        axes[2].plot(
            horarios,
            pings,
            color="orange",
            marker="o"
        )

        axes[2].set_title("Ping (ms)")
        axes[2].set_ylabel("ms")
        axes[2].grid(True)

        # Status da conexão
        cores = [
            "green" if s == "ONLINE" else "red"
            for s in status_list
        ]

        axes[3].scatter(
            horarios,
            [1] * len(horarios),
            c=cores,
            s=35
        )

        axes[3].set_title(
            "Status da conexão "
            "(verde = online, vermelho = offline)"
        )

        axes[3].set_yticks([])
        axes[3].grid(True)

        plt.tight_layout()

        plt.savefig(
            ARQUIVO_GRAFICO,
            dpi=300
        )

        print("Gráfico salvo:", ARQUIVO_GRAFICO)

        plt.show()

        plt.close(fig)

    except Exception as erro:

        print("Erro ao gerar gráfico:", erro)


# Programa principal
def main():

    preparar_csv()

    print("\nMonitoramento de internet iniciado!")
    print("Intervalo entre testes:", INTERVALO, "segundos")
    print("Pressione CTRL + C para encerrar.\n")

    try:

        while True:

            hora = datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )

            try:

                if verificar_internet():

                    print("Internet disponível. Realizando teste...")

                    test = speedtest.Speedtest()

                    test.get_best_server()

                    download = test.download() / 1_000_000
                    upload = test.upload() / 1_000_000
                    ping = test.results.ping

                    status = "ONLINE"

                else:

                    download = 0
                    upload = 0
                    ping = 0

                    status = "SEM INTERNET"

                print("\nData/Hora:", hora)
                print("Status:", status)
                print(f"Download: {download:.2f} Mbps")
                print(f"Upload: {upload:.2f} Mbps")
                print(f"Ping: {ping:.2f} ms")
                print("-" * 40)

            except Exception as erro:

                download = 0
                upload = 0
                ping = 0

                status = "FALHA NO TESTE"

                print("Erro durante o teste:", erro)
                print("O monitoramento continuará.")

            # Registra todos os resultados
            registrar_resultado(
                hora,
                download,
                upload,
                ping,
                status
            )

            time.sleep(INTERVALO)

    except KeyboardInterrupt:

        print("\nMonitoramento encerrado.")

    finally:

        gerar_grafico()


if __name__ == "__main__":
    main()
