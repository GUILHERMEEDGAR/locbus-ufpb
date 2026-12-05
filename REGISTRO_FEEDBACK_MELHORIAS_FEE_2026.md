# 📋 Registro de Feedbacks da FEE e Consolidação de Melhorias (Marco 9 — LocBUS)

**Projeto:** LocBUS — Telemetria e Rastreamento Colaborativo de Ônibus Intercampi (UFPB)  
**Etapa:** Marco 9 — Feedback, Melhorias e Consolidação dos Resultados / VA3  
**Data de Consolidação:** 02/12/2026  

---

## 1. Feedbacks Recebidos na FEE 2026 e Análise Crítica

Durante a apresentação na Feira de Engenharia e Empreendedorismo (FEE 2026), os avaliadores destacaram dois principais pontos de evolução para o sistema:

| # | Feedback Recebido na FEE | Classificação / Decisão | Status na PoC Atual | Justificativa Técnica e Econômica |
| :--- | :--- | :--- | :--- | :--- |
| **F1** | **Adicionar um Bot no WhatsApp** para consulta rápida de horários/previsão de chegada e alertas do circular. | **Pertinente — Roadmap de Próxima Fase (Trabalho Futuro)** | Não incorporado nesta entrega (registrado no Artigo IEEE e roadmap) | A ideia tem alto potencial de acessibilidade para os estudantes, mas sua operação contínua exige provisionamento de API oficial (WhatsApp Business API) ou gateway externo, além de homologação institucional junto à SULT/UFPB. Na PoC atual, priorizou-se a entrega em tempo real via PWA/SSE com custo zero de mensageria. |
| **F2** | **Integrar sinal LoRa junto ao celular embarcado** no ônibus para evitar qualquer perda de sinal fora da cobertura Wi-Fi/4G. | **Analisado Criticamente — Não Incorporado na PoC** | Não incorporado (registrado como extensão arquitetural futura) | Embora aumente a redundância em zonas de sombra prolongadas, a adição de transceptores LoRa embarcados e gateways receptores nos campi violaria o requisito **RNF03** (custo adicional nulo de hardware: R\$ 0,00). Além disso, restrições de *duty cycle* e baixa vazão do LoRa são já mitigadas na PoC pelo protocolo nativo **Store-and-Forward** (autonomia > 23 min, até 400 pontos offline) aliado ao *crowdsourcing* oportunista dos passageiros. |

---

## 2. Melhorias Implementadas na Consolidação (Pós-Auditoria & Pós-FEE)

1. **Store-and-Forward Offline Nativo no Android (`LocationService.java`):**
   - Implementação de fila persistente em `SharedPreferences` (`offline_queue`, capacidade de até 400 pontos) com descarga automática em lote (`/api/v1/telemetry/collaborative/batch`) ao reconectar na rede *eduroam*.
   - Coleta contínua de telemetria de qualidade Wi-Fi (`wifi_ssid`, `wifi_rssi`, `wifi_level`, `wifi_link_speed`) em segundo plano.
2. **Ordenação Cronológica Estrita no `/batch` (`app/services.py`):**
   - `CollaborativeBuffer.add_batch` passou a ordenar pontos por `client_timestamp` e preservar o carimbo temporal original do cliente, garantindo reconstrução fiel da trajetória após desconexões.
3. **Resiliência Cartográfica com Fallback Automático (`app/static/js/map.js`):**
   - Adicionado fallback automático de tiles do Google Maps para OpenStreetMap (`osmLayer`), evitando falhas visuais em redes com bloqueio ou indisponibilidade.
4. **Blindagem de Produção e Saneamento de Arquitetura:**
   - Flag `ENABLE_SIMULATION=false` em produção (`render.yaml`), retornando HTTP 403 em `/api/v1/simulation/step` e `/reset`.
   - Unificação de coordenadas do Terminal CCHLA (`-7.13955, -34.85062`) e remoção integral de referências legadas a BLE/MQTT no código, interface e artigo científico.

---

## 3. Consolidação dos Resultados Técnicos e Evidências (VA3 / Marco 10)

- **Suíte de Testes Automatizados (`pytest`):** **36/36 testes aprovados (100%)** em `1,86 s` (cobrindo `test_collaborative.py`, `test_tracker.py`, `test_stop_reports.py`, `test_simulation.py`, `test_sse.py`, `test_pwa.py` e `test_pedras_de_fogo.py`).
- **Disseminação SSE em Tempo Real:** Validada em testes ASGI (`test_sse.py`) com barramento *pub/sub* em memória para `status`, `telemetry` e `stop_report`.
- **Resiliência Offline (Store-and-Forward):** Fila persistente de até `400` pontos em `SharedPreferences` no Android e ingestão em lote (`/batch`, até `500` pontos/requisição) com ordenação cronológica por `client_timestamp` validada no Pytest.
- **Entregáveis Atualizados:**
  - Artigo Científico IEEE (PDF): `artigo_ieee_la/artigo_locbus_ieee_la.pdf`
  - Vídeo Pitch/Demonstrativo (< 5 min): `videos/locbus-pitch/out/LocBUS_Pitch_Reels_9x16.mp4` (~3m58s)
  - Pôster FEE 2026: `Poster_LocBUS_FEE_2026.pdf`
