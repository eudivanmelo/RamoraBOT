# 📝 CHANGELOG

---

## Version 1.0.0

### 01/11/2025: Sistema de Diálogos de Configuração

- **Implementação de diálogos especializados** para configurações avançadas:
  - **DeleterConfigDialog**: Configuração completa do sistema de deletar items com controle de intervalo (10s-300s) e habilitação/desabilitação
  - **SellItemsConfigDialog**: Diálogo abrangente para configuração de venda automática com abas para configurações gerais e coordenadas
  - **DistanceConfigDialog**: Diálogo para configuração de distância máxima (já implementado)
- **Sistema de abas no diálogo de venda** separando configurações gerais (NPC, máximo de items, mount, teleport) das coordenadas específicas
- **Integração completa com CharacterContainerWidget** através de botões de configuração ao lado dos checkboxes principais
- **Extensão do sistema de estilos QSS** com suporte a novos componentes (TabWidget, GroupBox, SpinBox, LineEdit, CheckBox melhorados)
- **Remoção de configurações avançadas da interface principal** movendo-as para diálogos especializados para melhor organização
- **Métodos getter para todas as configurações** permitindo acesso programático às configurações dos diálogos
- **Configurações padrão inteligentes** baseadas na análise do código existente no main.py e game.py

### 31/08/2025: Refatoração e melhorias

- **Separação dos widgets** em arquivos e pastas específicas (`widgets`, `dialogs`, `styles`).
- **Criação do HelpDialog** como `QDialog` estilizado, com suporte a múltiplos idiomas e carregamento dinâmico do `help.json`.
- **Novo sistema de estilos QSS** inspirado no Visual Studio Code para diálogos, listas e janela principal.
- **Adição de ícones SVG** para status online/offline em listas de personagens/processos.
- **Melhoria no tratamento de erros** de importação e carregamento de arquivos.
- **Estrutura de changelog** criada para registrar futuras alterações.
- **Implementação da classe `PlayerData`** para representar personagens, com status, nível, HP/MP e XP.
- **Widget de grupo** com visualização detalhada dos personagens, barras de HP/MP, botões de ação em lote e layout responsivo.
- **Menu superior customizado** com ações rápidas para configurações, ajuda, doações, GitHub e YouTube.
- **Suporte a agrupamento dinâmico de personagens** e integração de status online/offline diretamente na interface.
- **Refatoração do código principal** para integração dos novos widgets e estilos.

---