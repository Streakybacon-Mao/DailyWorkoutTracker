import streamlit as st
import pandas as pd
from datetime import date
import os
import io

# --- 1. 配置数据源 ---
STRENGTH_DATA = {
    "肩": ["哑铃推肩", "哑铃侧平举", "绳索面拉"],
    "胸": ["上斜卧推", "平板卧推", "蝴蝶机夹胸", "绳索下拉"],
    "背": ["高位下拉", "坐姿划船", "窄距下拉", "二头弯矩"],
    "腿": ["罗马尼亚硬拉", "保加利亚深蹲", "深蹲"]
}
AEROBIC_OPTIONS = ["爬坡", "游泳", "爬楼机"]
DB_FILE = "workout_log.csv"


# --- 2. 数据处理函数 ---
def load_data():
    if os.path.exists(DB_FILE):
        return pd.read_csv(DB_FILE)
    return pd.DataFrame(columns=["日期", "类型", "项目", "详情"])


def save_all_data(df):
    df.to_csv(DB_FILE, index=False, encoding='utf-8-sig')


def convert_df_to_excel(df):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='xlsxwriter') as writer:
        df.to_excel(writer, index=False, sheet_name='训练记录')
    return output.getvalue()


# --- 3. 界面布局 ---
st.set_page_config(page_title="健身助手", layout="centered")
st.title("🏋️ 训练记录与管理")

# 侧边栏
with st.sidebar:
    st.header("管理面板")
    selected_date = st.date_input("日期选择", date.today())
    st.divider()

    df = load_data()
    if not df.empty:
        st.write(f"总记录数: {len(df)}")
        # 导出 Excel
        excel_data = convert_df_to_excel(df)
        st.download_button(label="📥 导出全部为 Excel", data=excel_data,
                           file_name=f"workout_{date.today()}.xlsx", use_container_width=True)
    else:
        st.info("暂无数据")

# 分类标签页
tab_strength, tab_aerobic = st.tabs(["💪 力量训练", "🏃 有氧运动"])

# 力量训练输入
with tab_strength:
    c1, c2 = st.columns(2)
    with c1:
        part = st.selectbox("部位", list(STRENGTH_DATA.keys()))
        action = st.selectbox("具体动作", STRENGTH_DATA[part])
    with c2:
        w = st.number_input("重量(kg)", 0.0, 500.0, step=2.5)
        r = st.number_input("次数", 1, 100, step=1)
        s = st.number_input("组数", 1, 20, step=1)

    if st.button("提交力量训练", use_container_width=True):
        new_row = {"日期": str(selected_date), "类型": "力量", "项目": f"{part}-{action}", "详情": f"{w}kg/{r}次/{s}组"}
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        save_all_data(df)
        st.rerun()  # 提交后立即刷新

# 有氧运动输入
with tab_aerobic:
    a_type = st.selectbox("有氧项目", AEROBIC_OPTIONS)
    a_time = st.number_input("持续时间(分钟)", 1, 300, step=5)

    if st.button("提交有氧记录", use_container_width=True):
        new_row = {"日期": str(selected_date), "类型": "有氧", "项目": a_type, "详情": f"{a_time}分钟"}
        df = pd.concat([df, pd.DataFrame([new_row])], ignore_index=True)
        save_all_data(df)
        st.rerun()

# --- 4. 历史记录与删除功能 ---
st.divider()
st.subheader(f"📅 {selected_date} 的记录回顾")

# 重新读取数据以确保获取最新状态
df = load_data()
# 过滤当天记录，保留索引以便删除
df['日期'] = df['日期'].astype(str)
day_indices = df[df["日期"] == str(selected_date)].index

if len(day_indices) > 0:
    for idx in day_indices:
        # 为每条记录创建一个横向布局
        col_text, col_del = st.columns([0.8, 0.2])
        row = df.loc[idx]
        with col_text:
            st.write(f"**[{row['类型']}]** {row['项目']} | {row['详情']}")
        with col_del:
            # 使用唯一 key 避免按钮冲突
            if st.button("❌", key=f"del_{idx}"):
                df = df.drop(idx)
                save_all_data(df)
                st.rerun()

    st.divider()
    if st.button("🧹 清空当天全部记录", type="secondary"):
        df = df.drop(day_indices)
        save_all_data(df)
        st.rerun()
else:
    st.info("该日期暂无记录。")