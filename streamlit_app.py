import streamlit as st
import random

st.set_page_config(page_title="세로셈 친구", layout="centered")

st.markdown("# 🎈 세로셈 친구")
st.markdown("밝고 친절한 UI로 자리별 세로셈 원리를 단계적으로 연습해요.")

if 'page' not in st.session_state:
    st.session_state.page = '홈'
if 'problems' not in st.session_state:
    st.session_state.problems = []
if 'idx' not in st.session_state:
    st.session_state.idx = 0
if 'results' not in st.session_state:
    st.session_state.results = []

def generate_problem(mode):
    # multiplicand: 3-digit number as digits [백, 십, 일]
    while True:
        digits = [random.randint(1,9), random.randint(0,9), random.randint(0,9)]
        multiplier = random.randint(2,9)
        if mode == '올림 없는 곱셈':
            # ensure each digit * multiplier < 10
            if all(d * multiplier < 10 for d in digits):
                break
        else:
            break
    return {'digits': digits, 'mult': multiplier}

def start_practice(mode):
    st.session_state.problems = [generate_problem(mode) for _ in range(5)]
    st.session_state.idx = 0
    st.session_state.results = []
    st.session_state.page = '연습 문제'

page = st.sidebar.selectbox('이동', ['홈', '단계별 배우기', '연습 문제', '결과'], index=['홈','단계별 배우기','연습 문제','결과'].index(st.session_state.page))
st.session_state.page = page

if st.session_state.page == '홈':
    st.subheader('난이도 선택')
    mode = st.radio('문제 유형을 골라주세요', ('올림 없는 곱셈', '올림 있는 곱셈'))
    if st.button('연습 시작'):
        start_practice(mode)
    st.markdown('---')
    st.subheader('앱 소개')
    st.write('이 앱은 세로셈을 자리별로 나누어 연습하도록 설계되었습니다. 각 자리를 순서대로 입력하면 즉시 피드백을 받습니다.')

elif st.session_state.page == '단계별 배우기':
    st.subheader('세로셈 원리 (시각 설명)')
    st.markdown('1) 곱할 수(예: 243)와 한 자리 수(예: 6)를 준비합니다.')
    st.markdown('2) 먼저 일의 자리부터 곱하고, 다음에 십의 자리, 그다음 백의 자리 순서로 계산합니다.')
    st.markdown('3) 각 자리 계산은 해당 자리의 숫자 x 한 자리 수 입니다. 필요시 올림수를 다음 자리로 더합니다.')
    st.info('예: 243 × 6 → 일: 3×6=18(일에 8, 올림 1), 십: 4×6=24 + 올림1 =25(십에 5, 올림2), ...')

elif st.session_state.page == '연습 문제':
    if not st.session_state.problems:
        st.warning('먼저 홈에서 난이도를 선택하고 연습을 시작하세요.')
    else:
        i = st.session_state.idx
        prob = st.session_state.problems[i]
        digits = prob['digits']
        mult = prob['mult']
        st.subheader(f'문제 {i+1} / 5')
        st.markdown(f"**{digits[0]}{digits[1]}{digits[2]} × {mult}**")

        # initialize per-digit state
        key_base = f'p{i}'
        if f'{key_base}_step' not in st.session_state:
            st.session_state[f'{key_base}_step'] = '일'
            st.session_state[f'{key_base}_carry'] = 0

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown('### 백')
            st.write(digits[0])
        with col2:
            st.markdown('### 십')
            st.write(digits[1])
        with col3:
            st.markdown('### 일')
            st.write(digits[2])

        # Input order: 일 -> 십 -> 백 (units -> tens -> hundreds)
        units_input = st.number_input('일 자리 결과를 입력하세요', min_value=0, max_value=999, key=f'{key_base}_units')
        if st.button('확인(일)', key=f'{key_base}_check_units'):
            expected = digits[2] * mult
            if units_input == expected % 10 or units_input == expected:
                st.success('잘했어요! 다음은 십 자리입니다 🎉')
                st.session_state[f'{key_base}_step'] = '십'
            else:
                st.error('아쉽네요. 힌트를 확인해볼까요?')
                st.info(f"일 x {mult} = {digits[2]*mult}")

        tens_disabled = st.session_state[f'{key_base}_step'] != '십'
        tens_input = st.number_input('십 자리 결과를 입력하세요', min_value=0, max_value=999, key=f'{key_base}_tens', disabled=tens_disabled)
        if st.button('확인(십)', key=f'{key_base}_check_tens'):
            expected = digits[1] * mult
            if tens_input == expected % 10 or tens_input == expected:
                st.success('좋아요! 다음은 백 자리입니다 🎉')
                st.session_state[f'{key_base}_step'] = '백'
            else:
                st.error('다시 확인해보세요.')
                st.info(f"십 x {mult} = {digits[1]*mult}")

        hundreds_disabled = st.session_state[f'{key_base}_step'] != '백'
        hundreds_input = st.number_input('백 자리 결과를 입력하세요', min_value=0, max_value=999, key=f'{key_base}_hundreds', disabled=hundreds_disabled)
        if st.button('확인(백)', key=f'{key_base}_check_hundreds'):
            expected = digits[0] * mult
            if hundreds_input == expected % 10 or hundreds_input == expected:
                st.success('문제를 모두 입력했어요! 다음으로 넘어갑니다 🎉')
                # check full answer correctness (naive): compare assembled multiplication
                full_calc = (digits[0]*100 + digits[1]*10 + digits[2]) * mult
                # For simplicity check per-digit products equality
                correct_units = (digits[2]*mult) % 10 == (int(st.session_state[f'{key_base}_units']) % 10)
                correct_tens = (digits[1]*mult) % 10 == (int(st.session_state[f'{key_base}_tens']) % 10)
                correct_hundreds = (digits[0]*mult) % 10 == (int(st.session_state[f'{key_base}_hundreds']) % 10)
                all_correct = correct_units and correct_tens and correct_hundreds
                st.session_state.results.append({'problem':f"{digits[0]}{digits[1]}{digits[2]}×{mult}", 'ok': all_correct})
                # reset step storage for next problem
                st.session_state[f'p{st.session_state.idx}_step'] = 'done'
                if st.session_state.idx < 4:
                    st.session_state.idx += 1
                else:
                    st.session_state.page = '결과'
            else:
                st.error('다시 시도해보세요.')
                st.info(f"백 x {mult} = {digits[0]*mult}")

        st.markdown('---')
        st.markdown('오답 힌트 예시:')
        st.write(f"일 x {mult} = {digits[2]*mult}, 십 x {mult} = {digits[1]*mult}, 백 x {mult} = {digits[0]*mult}")

elif st.session_state.page == '결과':
    st.subheader('결과 확인')
    if not st.session_state.results:
        st.info('아직 완료된 연습이 없습니다.')
    else:
        oks = sum(1 for r in st.session_state.results if r['ok'])
        pct = int(oks / len(st.session_state.results) * 100)
        st.metric('정답률', f"{pct}%")
        for i, r in enumerate(st.session_state.results,1):
            st.write(f"{i}. {r['problem']} → {'O' if r['ok'] else 'X'}")
        if st.button('다시 도전'):
            st.session_state.problems = []
            st.session_state.results = []
            st.session_state.idx = 0
            st.session_state.page = '홈'
