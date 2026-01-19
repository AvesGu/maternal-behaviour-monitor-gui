import streamlit as st
import pandas as pd
import datetime

# 页面配置：手机端建议使用 centered 布局
st.set_page_config(page_title="Behavior Monitor Pro", layout="centered")

# 自定义 CSS 样式
st.markdown("""
<style>
    /* 统一样式：增大字体，增加圆角 */
    .stButton > button {
        border-radius: 10px !important;
        font-weight: bold !important;
        height: 60px !important;
        margin-bottom: 5px !important;
    }
    /* 第一排：黄色 (Self-oriented) */
    .yellow-btn button { 
        background-color: #FFF9C4 !important; 
        color: #827717 !important; 
        border: 2px solid #FBC02D !important; 
    }
    /* 第二排：绿色 (Active Maternal) */
    .green-btn button { 
        background-color: #C8E6C9 !important; 
        color: #1B5E20 !important; 
        border: 2px solid #43A047 !important; 
    }
    /* 第三排：红色 (Passive / Negative) */
    .red-btn button { 
        background-color: #FFCDD2 !important; 
        color: #B71C1C !important; 
        border: 2px solid #E53935 !important; 
    }
    /* 撤销按钮样式 */
    .undo-btn button {
        background-color: #F5F5F5 !important;
        color: #616161 !important;
        border: 1px solid #9E9E9E !important;
        height: 40px !important;
    }
</style>
""", unsafe_allow_html=True)

# 1. 初始化 Session State
if 'experiment_active' not in st.session_state:
    st.session_state.experiment_active = False
    st.session_state.data = []

# --- 配置页面 ---
if not st.session_state.experiment_active:
    st.title("⚙️ Experiment Config")
    
    mouse_ids_input = st.text_area("Female ID Sequence (separate by comma):", 
                                   value="F1, F2, F3, F4, F5, F6, F7, F8, F9, F10, F11, F12, F13, F14",
                                   help="Enter IDs in the order you will scan them.")
    total_scans_input = st.number_input("Total Scan Rounds (e.g., 30):", min_value=1, value=30)
    
    if st.button("🚀 Start Recording", use_container_width=True):
        st.session_state.mouse_ids = [x.strip() for x in mouse_ids_input.split(",")]
        st.session_state.total_scans = total_scans_input
        st.session_state.total_mice = len(st.session_state.mouse_ids)
        st.session_state.experiment_active = True
        st.rerun()

# --- 实验记录页面 ---
else:
    total_entries = len(st.session_state.data)
    current_scan = (total_entries // st.session_state.total_mice) + 1
    current_mouse_idx = total_entries % st.session_state.total_mice

    if current_scan <= st.session_state.total_scans:
        mouse_id = st.session_state.mouse_ids[current_mouse_idx]
        
        # 顶部进度展示
        st.write(f"**Round:** {current_scan} / {st.session_state.total_scans}")
        st.subheader(f"Current Female: :blue[{mouse_id}]")
        st.progress(current_mouse_idx / st.session_state.total_mice)

        # 记录函数
        def record(behavior):
            st.session_state.data.append({
                "Timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "Scan": current_scan,
                "Mouse_ID": mouse_id,
                "Behavior": behavior
            })
            st.rerun()

        # 第一排：黄色 (3个)
        st.write("---")
        st.caption("Self-oriented (Yellow)")
        c1, c2, c3 = st.columns(3)
        b_list1 = ["Self grooming", "Drinking (self)", "Feeding (self)"]
        for i, b in enumerate(b_list1):
            with [c1, c2, c3][i]:
                st.markdown('<div class="yellow-btn">', unsafe_allow_html=True)
                if st.button(b, key=f"y_{b}", use_container_width=True): record(b)
                st.markdown('</div>', unsafe_allow_html=True)

        # 第二排：绿色 (4个，2x2布局适合手机)
        st.caption("Active Maternal Care (Green)")
        c4, c5 = st.columns(2)
        b_list2 = ["Active nursing", "Licking/grooming pups", "Contact with pups", "Nest arranging/building"]
        for i, b in enumerate(b_list2):
            with [c4, c5][i % 2]:
                st.markdown('<div class="green-btn">', unsafe_allow_html=True)
                if st.button(b, key=f"g_{b}", use_container_width=True): record(b)
                st.markdown('</div>', unsafe_allow_html=True)

        # 第三排：红色 (3个)
        st.caption("Passive / Other (Red)")
        c6, c7, c8 = st.columns(3)
        b_list3 = ["Passive nursing", "Harmful care giving", "Ignore"]
        for i, b in enumerate(b_list3):
            with [c6, c7, c8][i]:
                st.markdown('<div class="red-btn">', unsafe_allow_html=True)
                if st.button(b, key=f"r_{b}", use_container_width=True): record(b)
                st.markdown('</div>', unsafe_allow_html=True)

        st.write("---")
        # 底部辅助功能
        col_f1, col_f2 = st.columns([1, 1])
        with col_f1:
            st.markdown('<div class="undo-btn">', unsafe_allow_html=True)
            if st.button("⬅️ Undo Last", use_container_width=True):
                if st.session_state.data:
                    st.session_state.data.pop()
                    st.rerun()
            st.markdown('</div>', unsafe_allow_html=True)
        with col_f2:
            if st.button("⏹️ End Early", use_container_width=True):
                st.session_state.total_scans = 0 # 强制跳转到结束页
                st.rerun()

    else:
        # --- 结果导出页 ---
        st.success("🎉 Experiment Completed!")
        if st.session_state.data:
            df = pd.DataFrame(st.session_state.data)
            
            # 统计展示：Behavior 为列，ID 为行
            st.write("### Summary Statistics")
            summary = df.groupby(['Mouse_ID', 'Behavior']).size().unstack(fill_value=0)
            st.dataframe(summary, use_container_width=True)

            csv = df.to_csv(index=False).encode('utf-8-sig')
            st.download_button("📥 Download Full CSV", csv, "results.csv", "text/csv", use_container_width=True)
        
        if st.button("Start New Experiment", type="primary", use_container_width=True):
            st.session_state.experiment_active = False
            st.session_state.data = []
            st.rerun()