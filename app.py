import streamlit as st
import copy
from itertools import permutations

# 核心運算邏輯
def can_place(board, piece, r, c):
    for pr in range(5):
        for pc in range(5):
            if piece[pr][pc] == 1:
                if r + pr >= 8 or c + pc >= 8 or board[r + pr][c + pc] == 1:
                    return False
    return True

def place_and_clear(board, piece, r, c):
    new_board = copy.deepcopy(board)
    for pr in range(5):
        for pc in range(5):
            if piece[pr][pc] == 1:
                new_board[r + pr][c + pc] = 1
    rows_to_clear = [i for i in range(8) if all(new_board[i][j] == 1 for j in range(8))]
    cols_to_clear = [j for j in range(8) if all(new_board[i][j] == 1 for j in range(8))]
    for row in rows_to_clear:
        for j in range(8): new_board[row][j] = 0
    for col in cols_to_clear:
        for i in range(8): new_board[i][col] = 0
    return new_board

def solve(board, pieces, step_history):
    if not pieces: return step_history
    current_piece = pieces[0]
    for r in range(8):
        for c in range(8):
            if can_place(board, current_piece, r, c):
                next_board = place_and_clear(board, current_piece, r, c)
                result = solve(next_board, pieces[1:], step_history + [next_board])
                if result: return result
    return None

# 網頁介面設計
st.set_page_config(page_title="棋盤遊戲計算機", layout="wide")
st.title("🧩 8x8 棋盤遊戲解題計算機")

if 'board' not in st.session_state:
    st.session_state.board = [[0]*8 for _ in range(8)]
if 'pieces' not in st.session_state:
    st.session_state.pieces = [[[0]*5 for _ in range(5)] for _ in range(3)]

col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("1. 設定 8x8 原始棋盤")
    st.caption("點擊切換：黑色代表已有方塊，白色代表空格")
    for r in range(8):
        cols = st.columns(8)
        for c in range(8):
            label = "⬛" if st.session_state.board[r][c] else "⬜"
            if cols[c].button(label, key=f"b_{r}_{c}"):
                st.session_state.board[r][c] = 1 - st.session_state.board[r][c]
                st.rerun()

with col2:
    st.subheader("2. 設定三個 5x5 棋子")
    p_idx = st.radio("選擇編輯對象", [0, 1, 2], format_func=lambda x: f"第 {x+1} 個棋子")
    for pr in range(5):
        p_cols = st.columns(5)
        for pc in range(5):
            p_label = "⬛" if st.session_state.pieces[p_idx][pr][pc] else "⬜"
            if p_cols[pc].button(p_label, key=f"p_{p_idx}_{pr}_{pc}"):
                st.session_state.pieces[p_idx][pr][pc] = 1 - st.session_state.pieces[p_idx][pr][pc]
                st.rerun()

if st.button("🚀 開始計算可行放置方法", type="primary", use_container_width=True):
    with st.spinner("思考中..."):
        success = False
        for p_order in permutations(range(3)):
            ordered_pieces = [st.session_state.pieces[i] for i in p_order]
            result = solve(st.session_state.board, ordered_pieces, [])
            if result:
                st.success(f"找到解法！建議順序：第 {p_order[0]+1}、{p_order[1]+1}、{p_order[2]+1} 號棋子")
                res_cols = st.columns(3)
                for i, step_board in enumerate(result):
                    with res_cols[i]:
                        st.write(f"第 {i+1} 步")
                        grid_html = "<div style='display: grid; grid-template-columns: repeat(8, 20px); gap: 2px;'>"
                        for row in step_board:
                            for cell in row:
                                color = "#333" if cell else "#eee"
                                grid_html += f"<div style='width:20px; height:20px; background:{color}; border:1px solid #ccc;'></div>"
                        grid_html += "</div>"
                        st.markdown(grid_html, unsafe_allow_html=True)
                success = True
                break
        if not success:
            st.error("抱歉，這三顆棋子目前放不進去！")

if st.button("🔄 重置所有設定"):
    st.session_state.board = [[0]*8 for _ in range(8)]
    st.session_state.pieces = [[[0]*5 for _ in range(5)] for _ in range(3)]
    st.rerun()