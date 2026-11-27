# Jogos de hoje (Fenix Play TV)
Monta o video diario vertical dos jogos do dia. Nao contem codigo de painel, senhas nem dados de clientes.
- Catalogo: proxy publico do painel (api/espn_scoreboard_proxy.php).
- Canais: Veja, Bolavip e Lance. So mostra o canal listado por 2 ou mais fontes, e nenhuma fonte que liste canal pode divergir por completo. Sem isso, o jogo fica sem canal. Nao usa padrao por liga.
- Fundo: baixado do painel na hora de gerar. Logo: marca Fenix do dono.
- Fontes: Anton e Barlow Condensed (SIL Open Font License 1.1).
- Musica: trilha original gerada por `gerar_musica.py` (sem amostras de terceiros, livre de direitos).
- Saida: Release `jogos-de-hoje`, arquivo `jogos-de-hoje.mp4` (URL fixa), atualizado todo dia pelo GitHub Actions.
