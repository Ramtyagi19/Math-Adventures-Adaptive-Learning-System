import streamlit as st
import time
from puzzle_generator import PuzzleGenerator
from performance_tracker import PerformanceTracker
from adaptive_engine import AdaptiveEngine

# Initialize session state
if 'tracker' not in st.session_state:
    st.session_state.tracker = PerformanceTracker()
if 'engine' not in st.session_state:
    st.session_state.engine = AdaptiveEngine()
if 'generator' not in st.session_state:
    st.session_state.generator = PuzzleGenerator()
if 'round' not in st.session_state:
    st.session_state.round = 1
if 'start_time' not in st.session_state:
    st.session_state.start_time = None
if 'question' not in st.session_state:
    st.session_state.question, st.session_state.correct_answer = None, None

st.title("🎯 Math Adventures — Adaptive Learning System")

# User info input
if 'user_name' not in st.session_state:
    name = st.text_input("👤 Enter your name:")
    level = st.selectbox("Choose starting difficulty:", ['Easy', 'Medium', 'Hard'])
    if st.button("Start Session"):
        st.session_state.user_name = name
        if level == 'Medium':
            st.session_state.engine.current_index = 1
        elif level == 'Hard':
            st.session_state.engine.current_index = 2
        st.session_state.start_session = True
        st.rerun()   # ✅ updated function name
else:
    engine = st.session_state.engine
    tracker = st.session_state.tracker
    generator = st.session_state.generator
    round_no = st.session_state.round

    st.subheader(f"Round {round_no} — Difficulty: {engine.difficulty_levels[engine.current_index]}")

    # Generate a new puzzle if none exists
    if st.session_state.question is None:
        q, ans = generator.generate_puzzle(engine.difficulty_levels[engine.current_index])
        st.session_state.question, st.session_state.correct_answer = q, ans
        st.session_state.start_time = time.time()

    # Show puzzle
    st.write(f"Solve: **{st.session_state.question}**")

    user_answer = st.text_input("Enter your answer:", key=f"ans_{round_no}")

    if st.button("Submit Answer"):
        end_time = time.time()
        response_time = round(end_time - st.session_state.start_time, 2)

        try:
            user_value = float(user_answer)
            correct = abs(user_value - st.session_state.correct_answer) < 0.01
        except:
            correct = False

        tracker.log_performance(correct, response_time)
        st.success("✅ Correct!") if correct else st.error(f"❌ Wrong! Correct answer: {st.session_state.correct_answer}")
        st.info(f"Time taken: {response_time} seconds")

        accuracy = tracker.get_accuracy()
        avg_time = tracker.get_average_time()
        next_diff = engine.update_difficulty(accuracy, avg_time)

        st.write(f"📊 Accuracy: {accuracy*100:.1f}% | ⏱️ Avg Time: {avg_time:.2f}s")
        st.write(f"➡️ Next Level: **{next_diff}**")

        # Move to next round
        st.session_state.round += 1
        st.session_state.question, st.session_state.correct_answer = None, None

        if st.session_state.round > 5:
            st.session_state.session_complete = True

        st.rerun()   # ✅ updated here too

    # End summary
    if 'session_complete' in st.session_state and st.session_state.session_complete:
        st.success("🎉 Session Complete!")
        st.write(f"**Player:** {st.session_state.user_name}")
        st.write(f"**Final Accuracy:** {tracker.get_accuracy()*100:.2f}%")
        st.write(f"**Average Time:** {tracker.get_average_time():.2f} seconds")
        st.write(f"**Recommended Next Difficulty:** {engine.difficulty_levels[engine.current_index]}")
        st.balloons()

        if st.button("🔁 Restart"):
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()   # ✅ final fix

