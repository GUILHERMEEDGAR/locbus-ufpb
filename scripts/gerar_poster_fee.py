"""
Gera o pôster digital (90 x 120 cm) do LocBUS para a Feira de Engenharias (FEE) 2026
baseado na estrutura institucional (UFPB / CEAR) de POSTER GRUPO 2_PROOF_FINAL.pptx.

Revisão Completa Padrão FEE / Rigor Acadêmico:
1. Privacidade e LGPD 100% cumprida: Prints do WhatsApp substituídos por balões autênticos
   anonimizados (sem dados pessoais, números ou memes, foco nas dores reais do transporte).
2. Tracker com Telemetria Operacional Real: Imagem atualizada com GPS ativo (36 km/h,
   142 pontos entregues, sinal eduroam -58 dBm, latência 218 ms e rota monitorada).
3. Interfaces Limpas: Mobile PWA sem corte na borda direita e itinerário recortado limpo.
4. Fluxo Acadêmico Perfeito: Seção 4 (Resultados e Discussão: Faixa de KPIs + Tabela 1 + Figura 4
   com interfaces + Discussão Analítica) -> Seção 5 (Conclusão) -> Seção 6 (Agradecimentos).
5. Eliminação de Redundâncias: Remoção de listas repetitivas, unificação de autores no cabeçalho
   e QR Code com URL em linha única sem quebra (locbus-ufpb.onrender.com).
6. Normas Científicas: Títulos padronizados (2. OBJETIVOS E MOTIVAÇÃO, 4. RESULTADOS E DISCUSSÃO),
   sigla SULT definida por extenso e notas 'Fonte: Elaborado pelos autores (2026)'.
"""
from pathlib import Path
from pptx import Presentation
from pptx.util import Cm, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.dml import MSO_LINE_DASH_STYLE

TEMPLATE_PATH = Path(r"c:\Users\guilherme\Documents\POSTER GRUPO 2_PROOF_FINAL.pptx")
OUTPUT_PATH = Path(r"e:\prof3\Poster_LocBUS_FEE_2026.pptx")
ASSETS_DIR = Path(r"e:\prof3\apresentacao_15min\assets")
ICON_PATH = Path(r"e:\prof3\app\static\icons\icon-512.png")
BADGE_LOGO_PATH = ASSETS_DIR / "logo_locbus_badge.png"
QR_PATH = ASSETS_DIR / "qr_code_locbus_site.png"
PRINT_WPP_1 = ASSETS_DIR / "print_dor_whatsapp_1.png"
PRINT_WPP_2 = ASSETS_DIR / "print_dor_whatsapp_2.png"
FIG1_COMP = ASSETS_DIR / "poster_fig1_comparativo.png"
FIG3_ARQ = ASSETS_DIR / "poster_fig3_arquitetura.png"
FIG5_COB = ASSETS_DIR / "poster_fig5_cobertura_rota.png"

# Paleta alinhada ao padrão institucional + identidade LocBUS
NAVY = RGBColor(15, 23, 42)        # #0F172A
BLUE = RGBColor(29, 78, 216)       # #1D4ED8
BLUE_LIGHT = RGBColor(239, 246, 255)  # #EFF6FF
EMERALD = RGBColor(5, 150, 105)    # #059669
EMERALD_BG = RGBColor(236, 253, 245)  # #ECFDF5
AMBER = RGBColor(180, 83, 9)       # #B45309
AMBER_BG = RGBColor(255, 251, 235) # #FFFBEB
SLATE = RGBColor(51, 65, 85)       # #334155
MUTED = RGBColor(100, 116, 139)    # #64748B
GRAY_BOX = RGBColor(248, 250, 252) # #F8FAFC
BORDER = RGBColor(203, 213, 225)   # #CBD5E1
DOT_GRAY = RGBColor(136, 136, 136) # #888888 (exato do template original)
BADGE_BG = RGBColor(241, 245, 249) # #F1F5F9 (fundo de alto contraste para número preto)
WHITE = RGBColor(255, 255, 255)
BLACK = RGBColor(17, 24, 39)       # Preto de alto contraste

FONT_MAIN = "Segoe UI"


def remove_shape(shape):
    sp = shape._element
    sp.getparent().remove(sp)


def style_run(run, size_pt, bold=False, color=BLACK, font_name=FONT_MAIN):
    run.font.name = font_name
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = color


def add_textbox(slide, left_cm, top_cm, width_cm, height_cm, text="",
                size_pt=28, bold=False, color=BLACK, align=PP_ALIGN.LEFT,
                line_spacing=1.15):
    tb = slide.shapes.add_textbox(Cm(left_cm), Cm(top_cm), Cm(width_cm), Cm(height_cm))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Cm(0.1)
    tf.margin_right = Cm(0.1)
    tf.margin_top = Cm(0.05)
    tf.margin_bottom = Cm(0.05)
    p = tf.paragraphs[0]
    p.alignment = align
    p.line_spacing = line_spacing
    if text:
        r = p.add_run()
        r.text = text
        style_run(r, size_pt, bold=bold, color=color)
    return tb


def add_section_header(slide, left_cm, top_cm, num_str, title_str):
    """Cabeçalho de tópico calibrado para 64 pt no número e 58 pt no título."""
    badge = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Cm(left_cm), Cm(top_cm), Cm(4.0), Cm(2.8)
    )
    badge.fill.solid()
    badge.fill.fore_color.rgb = BADGE_BG
    badge.line.color.rgb = DOT_GRAY
    badge.line.width = Pt(1.5)
    badge.adjustments[0] = 0.2
    tf = badge.text_frame
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = num_str
    style_run(r, 64, bold=True, color=BLACK, font_name="Times New Roman")

    tb = add_textbox(slide, left_cm + 4.4, top_cm, 33.8, 2.8,
                     title_str, size_pt=58, bold=True, color=NAVY)
    tb.text_frame.vertical_anchor = MSO_ANCHOR.MIDDLE


def add_divider(slide, left_cm, top_cm, width_cm):
    """Cria divisor PONTILHADO com a grossura exata de 10 pt (127000 EMUs) do template original."""
    conn = slide.shapes.add_connector(
        1, Cm(left_cm), Cm(top_cm), Cm(left_cm + width_cm), Cm(top_cm)
    )
    conn.line.color.rgb = DOT_GRAY  # #888888 do template original
    conn.line.width = Pt(10.0)      # 127000 EMUs = 10 pt idêntico ao original
    conn.line.dash_style = MSO_LINE_DASH_STYLE.ROUND_DOT
    return conn


def add_card(slide, left_cm, top_cm, width_cm, height_cm,
             bg_color=GRAY_BOX, border_color=BORDER, radius=0.06):
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Cm(left_cm), Cm(top_cm), Cm(width_cm), Cm(height_cm)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = bg_color
    card.line.color.rgb = border_color
    card.line.width = Pt(1.75)
    card.adjustments[0] = radius
    return card


def add_kpi_card(slide, left_cm, top_cm, width_cm, height_cm, val_text, label_text, acc_color, bg_color):
    """Card métrico de alto impacto para a faixa de KPIs dos Resultados."""
    card = add_card(slide, left_cm, top_cm, width_cm, height_cm, bg_color=bg_color, border_color=acc_color, radius=0.08)
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Cm(0.2)
    tf.margin_right = Cm(0.2)
    tf.margin_top = Cm(0.1)
    tf.margin_bottom = Cm(0.1)
    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.CENTER
    p0.space_after = Pt(2)
    r0 = p0.add_run()
    r0.text = val_text
    style_run(r0, 32, bold=True, color=acc_color)
    p1 = tf.add_paragraph()
    p1.alignment = PP_ALIGN.CENTER
    r1 = p1.add_run()
    r1.text = label_text
    style_run(r1, 16, bold=True, color=NAVY)
    return card


def add_flow_node_enxuto(slide, left_cm, top_cm, width_cm, height_cm,
                         tag, title, desc, bg_color, accent_color):
    """Nó do pipeline em versão enxuta, limpa e direta para evitar poluição visual."""
    card = add_card(slide, left_cm, top_cm, width_cm, height_cm,
                    bg_color=bg_color, border_color=accent_color, radius=0.06)
    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Cm(0.55)
    tf.margin_right = Cm(0.55)
    tf.margin_top = Cm(0.2)
    tf.margin_bottom = Cm(0.2)

    p0 = tf.paragraphs[0]
    p0.alignment = PP_ALIGN.LEFT
    p0.space_after = Pt(2)
    r_tag = p0.add_run()
    r_tag.text = tag.upper()
    style_run(r_tag, 19, bold=True, color=accent_color)

    r_title = p0.add_run()
    r_title.text = f"  |  {title}"
    style_run(r_title, 24, bold=True, color=NAVY)

    p1 = tf.add_paragraph()
    p1.alignment = PP_ALIGN.LEFT
    p1.line_spacing = 1.15
    r_desc = p1.add_run()
    r_desc.text = desc
    style_run(r_desc, 22, bold=False, color=SLATE)


def add_down_arrow(slide, center_x_cm, top_cm, height_cm=0.8, color=BLUE):
    arr = slide.shapes.add_shape(
        MSO_SHAPE.DOWN_ARROW, Cm(center_x_cm - 0.6), Cm(top_cm), Cm(1.2), Cm(height_cm)
    )
    arr.fill.solid()
    arr.fill.fore_color.rgb = color
    arr.line.fill.background()


def main():
    prs = Presentation(str(TEMPLATE_PATH))
    slide = prs.slides[0]

    # Remove elementos herdados do template original
    to_remove = [
        0, 4, 6, 7, 8, 9, 10, 12, 13,
        14, 15, 16, 17,
        23, 24, 25, 26, 27, 28, 29, 30,
        31, 32, 33, 34, 35, 36, 37, 38, 39, 40, 41, 42, 43,
        44, 45, 48, 50, 52
    ]
    for idx in sorted(to_remove, reverse=True):
        remove_shape(slide.shapes[idx])

    # Localiza e atualiza títulos preservados
    for sh in slide.shapes:
        if sh.has_text_frame:
            txt = sh.text.strip()
            if "MOBILITY SUMMIT" in txt:
                sh.left = Cm(16.0)
                sh.top = Cm(3.2)
                sh.width = Cm(59.0)
                sh.height = Cm(5.6)
                tf = sh.text_frame
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = tf.paragraphs[0]
                p.alignment = PP_ALIGN.CENTER
                p.clear()
                r = p.add_run()
                r.text = "FEIRA DE ENGENHARIAS (FEE) 2026"
                style_run(r, 80, bold=True, color=BLACK)
            elif "Desenvolvimento de um Conceito" in txt:
                sh.left = Cm(1.2)
                sh.top = Cm(12.0)
                sh.width = Cm(87.6)
                sh.height = Cm(12.2)
                tf = sh.text_frame
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                while len(tf.paragraphs) > 1:
                    p_el = tf.paragraphs[-1]._p
                    p_el.getparent().remove(p_el)
                p0 = tf.paragraphs[0]
                p0.alignment = PP_ALIGN.CENTER
                p0.space_after = Pt(8)
                p0.clear()
                r_title = p0.add_run()
                r_title.text = (
                    "LocBUS: Telemetria e Rastreamento Colaborativo de Baixo Custo "
                    "para o Transporte Universitário Intercampi"
                )
                style_run(r_title, 66, bold=True, color=NAVY)

                p_auth = tf.add_paragraph()
                p_auth.alignment = PP_ALIGN.CENTER
                p_auth.space_after = Pt(5)
                r_auth = p_auth.add_run()
                r_auth.text = "Guilherme Edgar C. S. R. Guedes¹ (Autor)  •  Prof. Dr. Oswaldo Hideo Ando Junior² (Orientador)"
                style_run(r_auth, 38, bold=False, color=BLACK)

                p_aff = tf.add_paragraph()
                p_aff.alignment = PP_ALIGN.CENTER
                r_aff = p_aff.add_run()
                r_aff.text = (
                    "Universidade Federal da Paraíba (UFPB) — Centro de Energias Alternativas "
                    "e Renováveis (CEAR)  •  Feira de Engenharias (FEE) 2026"
                )
                style_run(r_aff, 26, bold=False, color=SLATE)
            elif "App Rota Verde" in txt:
                sh.left = Cm(4.2)
                sh.top = Cm(114.6)
                sh.width = Cm(8.5)
                sh.height = Cm(4.8)
                tf = sh.text_frame
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                while len(tf.paragraphs) > 1:
                    p_el = tf.paragraphs[-1]._p
                    p_el.getparent().remove(p_el)
                p0 = tf.paragraphs[0]
                p0.alignment = PP_ALIGN.LEFT
                p0.clear()
                r = p0.add_run()
                r.text = "LocBUS\nUFPB // 2026"
                style_run(r, 18, bold=True, color=NAVY)
            elif "Autor Correspondente" in txt:
                sh.left = Cm(12.8)
                sh.top = Cm(114.7)
                sh.width = Cm(54.0)
                sh.height = Cm(4.8)
                tf = sh.text_frame
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                while len(tf.paragraphs) > 1:
                    p_el = tf.paragraphs[-1]._p
                    p_el.getparent().remove(p_el)
                p0 = tf.paragraphs[0]
                p0.alignment = PP_ALIGN.LEFT
                p0.space_after = Pt(3)
                p0.clear()
                r1 = p0.add_run()
                r1.text = "Protótipo Operacional: "
                style_run(r1, 21, bold=True, color=BLACK)
                r1v = p0.add_run()
                r1v.text = "Web / PWA Aberto (locbus-ufpb.onrender.com)  |  App Android Multi-Flavor (Kiosk + eduroam)"
                style_run(r1v, 21, bold=False, color=BLACK)

                p1 = tf.add_paragraph()
                p1.alignment = PP_ALIGN.LEFT
                r2 = p1.add_run()
                r2.text = "Validação Institucional: "
                style_run(r2, 20, bold=True, color=BLUE)
                r2v = p1.add_run()
                r2v.text = "Projeto PoC para Transporte Intercampi • Campus I ↔ CI Mangabeira • UFPB"
                style_run(r2v, 20, bold=False, color=SLATE)

    # Reposiciona logos preservados do topo esquerdo
    for sh in slide.shapes:
        if sh.shape_type == 13:  # PICTURE
            if sh.top.cm < 12 and sh.left.cm < 5:
                # Brasão UFPB
                sh.left = Cm(0.6)
                sh.top = Cm(1.6)
                sh.width = Cm(6.4)
                sh.height = Cm(7.8)
            elif sh.top.cm < 12 and 5 <= sh.left.cm < 20:
                # Logo institucional CEAR
                sh.left = Cm(7.4)
                sh.top = Cm(1.7)
                sh.width = Cm(7.8)
                sh.height = Cm(7.8)

    # Emblema Oficial do LocBUS no canto superior direito
    if BADGE_LOGO_PATH.exists():
        slide.shapes.add_picture(str(BADGE_LOGO_PATH), Cm(77.5), Cm(1.8), width=Cm(8.0), height=Cm(8.0))
    elif ICON_PATH.exists():
        slide.shapes.add_picture(str(ICON_PATH), Cm(77.5), Cm(1.8), width=Cm(8.0), height=Cm(8.0))

    # Ícone oficial no rodapé esquerdo
    if ICON_PATH.exists():
        slide.shapes.add_picture(str(ICON_PATH), Cm(0.9), Cm(115.2), width=Cm(2.9), height=Cm(2.9))

    # QR Code no canto direito do rodapé (com URL em linha única sem quebra)
    if QR_PATH.exists():
        add_card(slide, 83.0, 114.2, 5.8, 5.4, bg_color=WHITE, border_color=BORDER, radius=0.08)
        slide.shapes.add_picture(str(QR_PATH), Cm(83.3), Cm(114.3), width=Cm(5.2), height=Cm(5.2))
        add_textbox(slide, 67.0, 114.8, 15.5, 4.0,
                    "Teste o protótipo ao vivo:\nlocbus-ufpb.onrender.com",
                    size_pt=18, bold=True, color=NAVY, align=PP_ALIGN.RIGHT)

    # =========================================================================
    # COLUNA ESQUERDA (x = 0.6 .. 39.2 cm)
    # =========================================================================

    # --- SEÇÃO 1: INTRODUÇÃO ---
    add_section_header(slide, 0.6, 25.4, "1", "INTRODUÇÃO")
    add_textbox(
        slide, 1.2, 28.5, 37.8, 5.0,
        "O transporte circular intercampi (Campus I ↔ CI Mangabeira) carece de rastreamento "
        "em tempo real devido ao alto custo recorrente de soluções comerciais.",
        size_pt=36, color=BLACK, line_spacing=1.12
    )

    if FIG1_COMP.exists():
        slide.shapes.add_picture(str(FIG1_COMP), Cm(1.2), Cm(33.8), width=Cm(37.8), height=Cm(13.4))

    add_textbox(
        slide, 1.2, 47.4, 37.8, 1.8,
        "Figura 1: Comparativo de custo e arquitetura (AVL Comercial vs. LocBUS). Fonte: Elaborado pelos autores (2026).",
        size_pt=18, bold=True, color=SLATE, align=PP_ALIGN.CENTER
    )

    # --- SEÇÃO 2: OBJETIVOS E MOTIVAÇÃO (RELATOS REAIS ANONIMIZADOS - PADRÃO LGPD) ---
    add_divider(slide, 0.6, 49.6, 38.6)
    add_section_header(slide, 0.6, 50.4, "2", "OBJETIVOS E MOTIVAÇÃO")
    
    add_textbox(
        slide, 1.2, 53.4, 37.8, 4.6,
        "Validar rastreamento aberto com custo zero em planos celulares, unindo telemetria "
        "offline (eduroam) e crowdsourcing PWA.",
        size_pt=36, color=BLACK, line_spacing=1.12
    )

    # Imagens com os balões de relatos reais 100% anonimizados (conforme LGPD)
    if PRINT_WPP_1.exists():
        add_card(slide, 1.2, 58.3, 18.3, 17.1, bg_color=WHITE, border_color=EMERALD, radius=0.04)
        slide.shapes.add_picture(str(PRINT_WPP_1), Cm(1.35), Cm(58.5), width=Cm(18.0), height=Cm(16.7))

    if PRINT_WPP_2.exists():
        add_card(slide, 20.7, 58.3, 18.3, 17.1, bg_color=WHITE, border_color=EMERALD, radius=0.04)
        slide.shapes.add_picture(str(PRINT_WPP_2), Cm(20.85), Cm(58.5), width=Cm(18.0), height=Cm(16.7))

    add_textbox(
        slide, 1.2, 75.7, 37.8, 1.8,
        "Figura 2: Relatos reais anonimizados (LGPD) de atrasos e falta de aviso da SULT. Fonte: Elaborado pelos autores (2026).",
        size_pt=18, bold=True, color=SLATE, align=PP_ALIGN.CENTER
    )

    # --- SEÇÃO 3: MATERIAIS E MÉTODOS (DIAGRAMA VISUAL EM 4 CAMADAS) ---
    add_divider(slide, 0.6, 78.0, 38.6)
    add_section_header(slide, 0.6, 78.8, "3", "MATERIAIS E MÉTODOS")

    if FIG3_ARQ.exists():
        slide.shapes.add_picture(str(FIG3_ARQ), Cm(1.2), Cm(82.2), width=Cm(37.8), height=Cm(28.2))

    add_textbox(
        slide, 1.2, 110.8, 37.8, 1.8,
        "Figura 3: Arquitetura visual em 4 camadas do protótipo LocBUS. Fonte: Elaborado pelos autores (2026).",
        size_pt=18, bold=True, color=SLATE, align=PP_ALIGN.CENTER
    )

    # =========================================================================
    # COLUNA DIREITA (x = 40.7 .. 89.2 cm)
    # =========================================================================

    # --- SEÇÃO 4: RESULTADOS E DISCUSSÃO (FLUXO ACADÊMICO: KPIS + TABELA + FIGURA 4 + ANÁLISE) ---
    add_section_header(slide, 40.7, 25.4, "4", "RESULTADOS E DISCUSSÃO")

    # Faixa de 4 KPIs Principais em Destaque
    kpi_defs = [
        ("R$ 0/mês", "Custo Celular", EMERALD, EMERALD_BG, 41.2),
        ("~220 ms", "Latência SSE", BLUE, BLUE_LIGHT, 53.2),
        ("~25 min", "Autonomia Offline", AMBER, AMBER_BG, 65.2),
        ("100%", "36/36 Testes Pytest", NAVY, GRAY_BOX, 77.2),
    ]
    for val_t, lbl_t, acc_c, bg_c, x_pos in kpi_defs:
        add_kpi_card(slide, x_pos, 28.5, 11.6, 3.4, val_t, lbl_t, acc_c, bg_c)

    add_textbox(
        slide, 41.2, 32.2, 47.6, 1.2,
        "Tabela 1: Métricas Técnicas e Desempenho do Protótipo Operacional",
        size_pt=25, bold=True, color=NAVY, align=PP_ALIGN.CENTER
    )

    rows = [
        ("Parâmetro", "Resultado Alcançado", "Evidência / Tecnologia"),
        ("Latência SSE", "~220 ms ponta a ponta", "Streaming em tempo real"),
        ("Autonomia Offline", "400 pts (~25 min)", "Buffer eduroamQueue + /batch"),
        ("Fidelidade Viária", "855 vértices + 12 paradas", "OSRM Campus I ↔ CI"),
        ("Ecossistema", "PWA + 3 APKs Android", "LocBUS, Tracker e MockGPS"),
        ("Confiabilidade", "36 / 36 testes (100%)", "Suíte automatizada Pytest"),
    ]
    tbl_shape = slide.shapes.add_table(len(rows), 3, Cm(41.2), Cm(33.5), Cm(47.6), Cm(11.6))
    tbl = tbl_shape.table
    tbl.columns[0].width = Cm(14.8)
    tbl.columns[1].width = Cm(16.8)
    tbl.columns[2].width = Cm(16.0)

    for r_idx, row_data in enumerate(rows):
        is_hdr = (r_idx == 0)
        for c_idx, val in enumerate(row_data):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Cm(0.3)
            cell.margin_right = Cm(0.3)
            cell.margin_top = Cm(0.12)
            cell.margin_bottom = Cm(0.12)
            cell.fill.solid()
            if is_hdr:
                cell.fill.fore_color.rgb = NAVY
            elif r_idx % 2 == 1:
                cell.fill.fore_color.rgb = BLUE_LIGHT
            else:
                cell.fill.fore_color.rgb = WHITE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT
            run = p.add_run()
            run.text = val
            style_run(
                run,
                21 if is_hdr else 20,
                bold=(is_hdr or c_idx == 1),
                color=WHITE if is_hdr else (BLUE if c_idx == 1 else BLACK)
            )

    add_textbox(
        slide, 41.2, 45.3, 47.6, 0.8,
        "Fonte: Elaborado pelos autores (2026).",
        size_pt=17, bold=False, color=MUTED, align=PP_ALIGN.RIGHT
    )

    # Figura 4: Showcase com as 4 telas operacionais dentro de Resultados e Discussão
    add_textbox(
        slide, 41.2, 46.3, 47.6, 1.3,
        "Figura 4: Interfaces Operacionais do LocBUS (Web Desktop, Cockpit Tracker e PWA)",
        size_pt=25, bold=True, color=NAVY, align=PP_ALIGN.CENTER
    )

    # Fileira Superior (y = 47.8 .. 63.4 cm, h = 15.6 cm)
    # Imagem 1: Mapa Desktop
    desk_path = ASSETS_DIR / "novo_site_desktop_mapa.png"
    if desk_path.exists():
        add_card(slide, 41.2, 47.8, 25.0, 15.6, bg_color=WHITE, border_color=BORDER, radius=0.04)
        slide.shapes.add_picture(str(desk_path), Cm(41.4), Cm(48.0), width=Cm(24.6), height=Cm(13.0))
        add_textbox(slide, 41.2, 61.2, 25.0, 2.0,
                    "Mapa em Tempo Real • 12 Paradas + Traçado OSRM",
                    size_pt=17, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    # Imagem 2: Tracker com dados reais ativos (demo=1)
    track_path = ASSETS_DIR / "novo_site_tracker_eduroam.png"
    if track_path.exists():
        add_card(slide, 66.8, 47.8, 22.0, 15.6, bg_color=WHITE, border_color=BORDER, radius=0.04)
        slide.shapes.add_picture(str(track_path), Cm(67.0), Cm(48.0), width=Cm(21.6), height=Cm(13.0))
        add_textbox(slide, 66.8, 61.2, 22.0, 2.0,
                    "Cockpit Tracker • 36 km/h, 142 pts, eduroam -58 dBm",
                    size_pt=17, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    # Fileira Inferior (y = 64.0 .. 81.2 cm, h = 17.2 cm)
    # Imagem 3: Mobile PWA sem cortes
    mob_pwa = ASSETS_DIR / "novo_site_mobile_pwa.png"
    if mob_pwa.exists():
        add_card(slide, 41.2, 64.0, 9.8, 17.2, bg_color=WHITE, border_color=BORDER, radius=0.05)
        slide.shapes.add_picture(str(mob_pwa), Cm(41.4), Cm(64.2), width=Cm(9.4), height=Cm(14.6))
        add_textbox(slide, 41.0, 79.0, 10.2, 1.8, "App PWA Móvel\n(Mapa + ETA)",
                    size_pt=16, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    # Imagem 4: Itinerário limpo
    itin_path = ASSETS_DIR / "novo_site_itinerario.png"
    if itin_path.exists():
        add_card(slide, 51.5, 64.0, 14.5, 17.2, bg_color=WHITE, border_color=BORDER, radius=0.05)
        slide.shapes.add_picture(str(itin_path), Cm(51.7), Cm(64.2), width=Cm(14.1), height=Cm(14.6))
        add_textbox(slide, 51.5, 79.0, 14.5, 1.8, "Grade das 12 Paradas\n(Horários Oficiais)",
                    size_pt=16, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    # Figura 5: Diagrama visual de Cobertura & Resiliência na Rota (substitui card de texto longo)
    if FIG5_COB.exists():
        add_card(slide, 66.5, 64.0, 22.3, 17.2, bg_color=BLUE_LIGHT, border_color=BLUE, radius=0.05)
        slide.shapes.add_picture(str(FIG5_COB), Cm(66.7), Cm(64.2), width=Cm(21.9), height=Cm(16.1))
        add_textbox(slide, 66.5, 80.3, 22.3, 1.0, "Figura 5: Cobertura híbrida na rota",
                    size_pt=14, bold=True, color=NAVY, align=PP_ALIGN.CENTER)

    add_textbox(
        slide, 41.2, 81.4, 47.6, 0.8,
        "Fonte: Elaborado pelos autores (2026).",
        size_pt=17, bold=False, color=MUTED, align=PP_ALIGN.RIGHT
    )

    # --- SEÇÃO 5: CONCLUSÃO ---
    add_divider(slide, 40.8, 82.6, 48.0)
    add_section_header(slide, 40.7, 83.4, "5", "CONCLUSÃO")
    add_textbox(
        slide, 41.2, 86.5, 47.6, 6.4,
        "O LocBUS comprovou viabilidade técnica, custo nulo em dados celulares e prontidão para "
        "uso na UFPB, oferecendo arquitetura aberta e escalável para o transporte universitário.",
        size_pt=36, color=BLACK, line_spacing=1.14
    )

    # --- SEÇÃO 6: AGRADECIMENTOS ---
    add_divider(slide, 40.8, 93.8, 48.0)
    add_section_header(slide, 40.7, 94.6, "6", "AGRADECIMENTOS")
    add_textbox(
        slide, 41.2, 97.7, 47.6, 8.0,
        "À Universidade Federal da Paraíba (UFPB), ao CEAR, ao Departamento de Engenharia Elétrica "
        "e aos estudantes participantes da validação em campo.",
        size_pt=36, color=BLACK, line_spacing=1.14
    )

    prs.save(str(OUTPUT_PATH))
    print("Saved:", OUTPUT_PATH)


if __name__ == "__main__":
    main()
