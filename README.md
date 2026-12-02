# Mo'bo'é

**Mo'bo'é** ("ensinar", de forma clara) é um jogo de tabuleiro controlado exclusivamente por **comandos de voz** que une tecnologia, linguagem e o trabalho com a língua. O próprio nome do aplicativo foi escolhido como forma de homenagem à língua indígena.

Idealizado por **Iranildo** (estudante de Bacharelado Interdisciplinar em Ciência e Tecnologia) e **Iacy** (mulher indígena e estudante de Licenciatura em Letras — Português), ambos vinculados à **UFERSA**, o projeto nasce dessa troca entre tecnologia e linguagem.

---

## Sobre o Jogo

Em **Mo'bo'é**, o jogador guia o personagem principal por um tabuleiro para coletar medalhas espalhadas pelo cenário usando **apenas a voz**.

* **Controle por voz:** emita comandos de localização para movimentar o personagem pelo tabuleiro.
* **Objetivo:** colete todas as medalhas disponíveis para concluir a partida.
* **Tela pós-partida e IA:** ao coletar todas as medalhas, o jogador é direcionado a uma tela onde visualiza o que foi processado pela IA de transcrição (**Faster-Whisper**) e pelo modelo de linguagem (**`llama3.1:8b`**).

---

## Funcionalidades e Configurações

* **Tamanhos de tabuleiro configuráveis:** escolha entre grades **4x4**, **5x5**, **6x6** e **7x7**.
* **Suporte bilíngue (PT-BR e Inglês):** alternância de idioma tanto na interface quanto nos comandos de voz para mover o personagem.
* **Escala de widgets:** ajuste o tamanho dos elementos da interface para torná-los maiores ou menores conforme a preferência do usuário.
* **Temas visuais:** suporte a **modo claro** e **modo escuro**.

---

## Stack Tecnológica

* **Linguagem e Interface:** Python com **CustomTkinter**
* **Transcrição de áudio:** Faster-Whisper
* **Modelo de linguagem (LLM):** `llama3.1:8b` via **Ollama**

---

## Instalação e Execução

1. **Pré-requisito — Python:** certifique-se de ter o **Python** instalado na sua máquina.

2. **Instale as dependências Python:**

   ```bash
   pip install -r requirements.txt
   ```

3. **Instale o Ollama e baixe o modelo `llama3.1:8b`:**
   * Acesse [Ollama — Llama 3.1](https://ollama.com/library/llama3.1), instale o Ollama e baixe o modelo `llama3.1:8b` antes de iniciar o jogo.

---

## Autores

Idealizado por **Iranildo** (Bacharelado Interdisciplinar em Ciência e Tecnologia — UFERSA) e **Iacy** (Licenciatura em Letras — Português — UFERSA).

---

## Licença

Este projeto está sob a licença **MIT**.
