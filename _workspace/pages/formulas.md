---
title: "부록 A. 수식과 기호 정리"
---

# 부록 A. 수식과 기호 정리

이 부록은 본문에 나온 기호와 식을 한곳에 모은 것입니다. 첫 절은 모든 챕터가 같은 뜻으로 쓰는 공통 표기이고, 이어지는 절은 Ch02부터 Ch14까지 챕터별로 식을 정리한 표입니다. 각 표에서 "나오는 곳"은 식을 처음 설명하는 절이고, "dl4aice에서 쓰이는 자리"는 이 식이 dl4aice의 코드나 설명에서 어느 부분에 해당하는지를 적은 것입니다. dl4aice에서 직접 쓰이지 않는 식은 그렇게 적었습니다.

## 공통 표기

| 대상 | 표기 | 설명 |
|---|---|---|
| 표본 수, 특성 수, 클래스 수 | $n$, $d$, $K$ | 표의 행 수, 특성 열 수, 분류에서 범주의 수 |
| $i$번째 표본의 입력과 정답 | $\mathbf{x}^{(i)}$, $y^{(i)}$ | 위첨자의 둥근 괄호는 표본 번호입니다 |
| $j$번째 특성 | $x_j$ | 아래첨자는 특성 번호입니다 |
| 가중치와 편향 | $\mathbf{w}=(w_1,\dots,w_d)$, $b$ | dl4aice Ch03의 가중치, 편향과 같은 이름입니다 |
| 가중합 | $z = \mathbf{w}\cdot\mathbf{x} + b$ | dl4aice Ch03의 `z` 입니다 |
| 예측값 | $\hat{y}$ | 분류에서는 양성일 확률도 $\hat{y}$ 로 쓰고, 다중분류에서는 클래스별로 $\hat{y}_k$ 라고 씁니다 |
| 손실과 평균 손실 | $L$ | 표본 하나의 손실과 표본 전체의 평균 손실에 같은 기호를 쓰며, 어느 쪽인지는 문장으로 구분합니다 |
| 학습률 | $\eta$ | 코드에서는 `lr` 또는 `learning_rate` 입니다 |
| 기울기 | $\dfrac{\partial L}{\partial w_j}$, 모은 것은 $\nabla L$ | 손실을 파라미터 하나로 편미분한 값과 그 값을 모은 벡터입니다 |
| 시그모이드 | $\sigma(z) = \dfrac{1}{1+e^{-z}}$ | 표준편차와 구분하려고 표준편차에는 아래첨자를 붙입니다 |
| 로그 | $\log$ | 자연로그입니다. 밑이 2인 경우만 $\log_2$ 로 적으며 엔트로피에서 쓰입니다 |
| 평균, 표준편차, 분산 | $\bar{x}$ 또는 $\mu$, $\sigma_x$ 또는 $s$, $\sigma_x^2$ | 표준편차에는 항상 아래첨자나 $s$ 를 붙입니다 |
| 벡터와 행렬 | $\mathbf{x}$, $\mathbf{X}$ | 벡터는 굵은 소문자, 행렬은 굵은 대문자입니다 |
| 층 번호와 층별 값 | $z^{[l]}$, $\mathbf{z}^{[l]}$, $\mathbf{a}^{[l]}$, $\mathbf{W}^{[l]}$, $\mathbf{b}^{[l]}$ | Ch11부터 쓰며 위첨자의 대괄호는 층 번호입니다. $\mathbf{a}^{[0]}=\mathbf{x}$, $\hat{y}=\mathbf{a}^{[L]}$ 이고, $\mathbf{W}^{[l]}$ 의 모양은 (이 층 노드 수)$\times$(앞 층 노드 수)입니다 |
| 활성화 함수와 그 미분 | $f$, $f'$ | 층의 활성화 함수는 $f^{[l]}$ 로도 씁니다 |
| 오차 신호 | $\boldsymbol{\delta}^{[l]} = \dfrac{\partial L}{\partial \mathbf{z}^{[l]}}$ | Ch12부터 씁니다. 층 $l$ 의 가중합이 손실에 주는 영향이며 길이는 이 층의 노드 수입니다 |
| 미니배치 크기와 배치 안의 표본 | $B$, 위첨자 $(s)$ | Ch06의 배치 크기 $B$ 를 Ch12~Ch14에서도 같은 뜻으로 씁니다. 미니배치 안의 $s$ 번째 표본은 $\boldsymbol{\delta}^{[l](s)}$ 처럼 위첨자 $(s)$ 로 표시합니다 |
| 모멘텀과 이동평균의 계수 | $\beta$, $\rho$, $m$ | $\beta$ 는 모멘텀의 계수, $\rho$ 는 RMSProp의 계수입니다. 배치 정규화의 이동평균 계수는 $m$ 으로 씁니다. Ch13에서 $m$ 은 Adam의 1차 모멘트이기도 하므로 문맥으로 구분합니다 |
| Adam의 기호 | $\beta_1$, $\beta_2$, $\epsilon$, $m_t$, $v_t$ | $\beta_1,\beta_2$ 는 두 이동평균의 계수, $m_t$ 는 기울기의 이동평균(1차 모멘트), $v_t$ 는 기울기 제곱의 이동평균(2차 모멘트), $\epsilon$ 은 0으로 나누지 않게 더하는 작은 수입니다. 보정한 값은 $\hat{m}_t,\hat{v}_t$ 입니다 |
| 드롭아웃 | $p$, $r_j$ | $p$ 는 노드를 끄는 비율(Keras `Dropout(p)` 의 인자와 같은 뜻)이고 $r_j$ 는 노드 $j$ 의 마스크(0 또는 1)입니다 |
| 배치 정규화 | $\gamma$, $\beta_{\text{bn}}$, $\mu_B$, $\sigma_B^2$ | 모멘텀 계수 $\beta$ 와 겹치지 않도록 이동량은 $\beta_{\text{bn}}$ 으로 씁니다. $\mu_B,\sigma_B^2$ 는 미니배치의 평균과 분산입니다 |
| 규제의 세기 | $\lambda$ | Ch09의 L2 벌점 계수와 같으며 Ch14에서 신경망의 가중치 행렬에 씁니다 |
| 파라미터 전체 | $\theta$ | Ch01에서 모델 $\hat{y}=f(\mathbf{x};\theta)$ 의 파라미터를 통틀어 부르는 기호입니다 |

통계의 편향-분산에서 말하는 편향과 모델 파라미터인 편향 $b$ 는 다른 개념입니다. Ch09에서 둘을 구분합니다. Ch13의 Adam에 나오는 편향 보정은 이동평균이 0에서 시작해 실제 평균보다 작게 나오는 치우침을 고치는 것으로, 앞의 두 편향과 또 다른 뜻입니다. 정규화는 regularization의 뜻으로만 쓰고, 값을 0과 1 사이에 놓는 변환은 "정규화(MinMax 스케일링)"이라고 풀어 씁니다.

## Ch02 이 교재에 필요한 수학

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 내적 | $\mathbf{w}\cdot\mathbf{x} = \sum_{j=1}^{d} w_j x_j$ | [2.1절](ch02.html) | Ch03 3.1절의 `np.dot(w, x)` |
| 가중합 | $z = \mathbf{w}\cdot\mathbf{x} + b$ | [2.1절](ch02.html) | Ch03 3.1절의 뉴런 계산 `z = np.dot(w, x) + b` |
| 표본 전체의 가중합 | $\mathbf{z} = \mathbf{X}\mathbf{w} + b$ | [2.2절](ch02.html) | Ch03 3.2절의 `x @ W1 + b1` |
| 행렬 곱의 모양 규칙 | $(n, d)\cdot(d, m)\to(n, m)$ | [2.2절](ch02.html) | Ch03 3.2절의 가중치 행렬 모양, Ch04 4.5절 `summary()` |
| 도함수의 정의 | $f'(x) = \lim_{h\to0}\dfrac{f(x+h) - f(x)}{h}$ | [2.4절](ch02.html) | 코드에 직접 나오지 않음. Ch03 3.4절 역전파의 바탕 |
| 거듭제곱의 미분 | $\dfrac{d}{dx}x^n = n\,x^{n-1}$ | [2.4절](ch02.html) | 코드에 직접 나오지 않음 |
| 지수 함수의 미분 | $\dfrac{d}{dx}e^x = e^x$ | [2.4절](ch02.html) | 코드에 직접 나오지 않음 |
| 로그의 미분 | $\dfrac{d}{dx}\log x = \dfrac{1}{x}$ | [2.4절](ch02.html) | 코드에 직접 나오지 않음 |
| 상수배와 합의 미분 | $\dfrac{d}{dx}\bigl(c f + g\bigr) = c f' + g'$ | [2.4절](ch02.html) | 코드에 직접 나오지 않음 |
| 편미분 | $\dfrac{\partial f}{\partial w_1}$ | [2.5절](ch02.html) | Ch03 3.4절에서 가중치별 수정 방향을 구하는 계산 |
| 기울기 벡터 | $\nabla f = \left(\dfrac{\partial f}{\partial w_1},\ \dfrac{\partial f}{\partial w_2},\ \dots\right)$ | [2.5절](ch02.html) | Ch03 3.4절 역전파가 구하는 값 |
| 연쇄법칙 | $\dfrac{dL}{dw} = \dfrac{dL}{du}\cdot\dfrac{du}{dw}$ | [2.6절](ch02.html) | Ch03 3.4절 역전파가 층을 거슬러 가는 계산 |
| 지수의 성질 | $e^{a}e^{b} = e^{a+b},\ e^{-a} = \dfrac{1}{e^{a}}$ | [2.7절](ch02.html) | Ch03 3.3절 sigmoid, softmax 식 |
| 로그의 성질 | $\log(ab) = \log a + \log b,\ \log\dfrac{a}{b} = \log a - \log b,\ \log(a^k) = k\log a$ | [2.7절](ch02.html) | 코드에 직접 나오지 않음. Ch05 2절 교차 엔트로피 손실의 바탕 |
| 합 기호 | $\sum_{i=1}^{n} a_i = a_1 + a_2 + \cdots + a_n$ | [2.8절](ch02.html) | 손실 식의 표기. 코드에서는 `np.sum`, `mean` 으로 나타남 |
| 합 기호의 규칙 | $\sum_{i=1}^{n} c\,a_i = c\sum_{i=1}^{n} a_i,\ \sum_{i=1}^{n} c = nc$ | [2.8절](ch02.html) | 코드에 직접 나오지 않음 |

## Ch03 데이터를 요약하는 통계

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 평균 | $\bar{x} = \dfrac{1}{n}\sum_{i=1}^{n} x^{(i)}$ | [3.1절](ch03.html) | Ch02 2.3절 `fillna(df['col'].mean())`, 2.2절 `describe()` |
| 분산 | $\sigma_x^2 = \dfrac{1}{n}\sum_{i=1}^{n}\left(x^{(i)}-\bar{x}\right)^2$ | [3.2절](ch03.html) | Ch02 2.2절 `describe()` 의 std가 이 값의 제곱근과 관련됨 |
| 표준편차 | $\sigma_x = \sqrt{\sigma_x^2}$ | [3.2절](ch03.html) | Ch02 2.6절 `StandardScaler` |
| 사분위 범위 | $IQR = Q_3 - Q_1$ | [3.3절](ch03.html) | Ch02 2.4절 `iqr = q3 - q1` |
| 이상치 하한 | $\text{하한} = Q_1 - 1.5\,IQR$ | [3.3절](ch03.html) | Ch02 2.4절 `q1 - 1.5 * iqr` |
| 이상치 상한 | $\text{상한} = Q_3 + 1.5\,IQR$ | [3.3절](ch03.html) | Ch02 2.4절 `q3 + 1.5 * iqr` |
| 공분산 | $\mathrm{cov}(x,y) = \dfrac{1}{n}\sum_{i=1}^{n}\left(x^{(i)}-\bar{x}\right)\left(y^{(i)}-\bar{y}\right)$ | [3.5절](ch03.html) | 코드에 직접 나오지 않음. 아래 상관계수의 분자 |
| 상관계수 | $r = \dfrac{\mathrm{cov}(x,y)}{\sigma_x\,\sigma_y}$ | [3.5절](ch03.html) | Ch02 2.2절 `df.corr()` 와 상관 히트맵 |
| 확률 | $P(A)=\dfrac{n(A)}{n}$ | [3.7절](ch03.html) | 코드에 직접 나오지 않음 |
| 조건부 확률 | $P(C\mid A) = \dfrac{P(A \text{ 그리고 } C)}{P(A)} = \dfrac{n(A \text{ 그리고 } C)}{n(A)}$ | [3.7절](ch03.html) | Ch07 7.4절 정밀도를 조건부 확률로 읽는 해석 |
| 곱셈 규칙 | $P(A\text{ 그리고 }C) = P(A)\,P(C\mid A)$ | [3.7절](ch03.html) | 코드에 직접 나오지 않음 |

## Ch04 특성 변환과 데이터 분리의 원리

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 유클리드 거리 | $d(\mathbf{a},\mathbf{b}) = \sqrt{\sum_{j=1}^{d} (a_j - b_j)^2}$ | [4.3절](ch04.html) | Ch02 2.6절 스케일링이 필요한 이유 중 거리 기반 모델 |
| 표준화 | $x' = \dfrac{x - \mu_j}{\sigma_j}$ | [4.4절](ch04.html) | Ch02 2.6절 `StandardScaler` |
| MinMax 스케일링 | $x' = \dfrac{x - x_{\min}}{x_{\max} - x_{\min}}$ | [4.4절](ch04.html) | Ch02 2.6절 `MinMaxScaler` |
| 테스트 데이터의 표준화 | $x'_{\text{test}} = \dfrac{x_{\text{test}} - \mu_{tr}}{\sigma_{tr}}$ | [4.6절](ch04.html) | Ch02 2.7절 학습 데이터에 `fit_transform`, 테스트 데이터에 `transform` |
| 테스트 데이터의 MinMax | $x'_{\text{test}} = \dfrac{x_{\text{test}} - x_{\min,tr}}{x_{\max,tr}-x_{\min,tr}}$ | [4.6절](ch04.html) | Ch02 2.7절 같은 순서 |

## Ch05 선형회귀와 손실 함수

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 선형회귀 모델(특성 1개) | $\hat{y} = wx + b$ | [5.1절](ch05.html) | Ch03 3.1절 뉴런 하나의 계산에서 특성이 하나인 경우 |
| 잔차 | $e^{(i)} = y^{(i)} - \hat{y}^{(i)}$ | [5.2절](ch05.html) | Ch07 7.6절 회귀 지표가 잔차로 계산됨 |
| 평균제곱오차 | $\text{MSE} = \dfrac{1}{n}\sum_{i=1}^{n}\bigl(y^{(i)} - \hat{y}^{(i)}\bigr)^2$ | [5.3절](ch05.html) | Ch05 2절 `loss='mse'` |
| 평균절대오차 | $\text{MAE} = \dfrac{1}{n}\sum_{i=1}^{n}\bigl\lvert y^{(i)} - \hat{y}^{(i)}\bigr\rvert$ | [5.3절](ch05.html) | Ch05 2절 `metrics=['mae']` |
| 손실 곡선의 꼴 | $L(w) = 7.5(w - 1.4)^2 + 0.05$ | [5.4절](ch05.html) | 코드에 직접 나오지 않음. Ch05 본문의 점 4개 예에서 나온 식 |
| 평균제곱오차의 기울기 | $\dfrac{\partial L}{\partial w} = -\dfrac{2}{n}\sum_{i=1}^{n} x^{(i)}\bigl(y^{(i)} - \hat{y}^{(i)}\bigr)$ | [5.5절](ch05.html) | Ch03 3.4절 "수정 방향"에 해당하며 `fit` 이 내부에서 계산 |
| 편향의 기울기 | $\dfrac{\partial L}{\partial b} = -\dfrac{2}{n}\sum_{i=1}^{n}\bigl(y^{(i)} - \hat{y}^{(i)}\bigr)$ | [5.5절](ch05.html) | 같은 자리 |
| 최소제곱 해(기울기) | $w = \dfrac{\mathrm{cov}(x, y)}{\sigma_x^2} = \dfrac{\sum (x^{(i)} - \bar{x})(y^{(i)} - \bar{y})}{\sum (x^{(i)} - \bar{x})^2}$ | [5.5절](ch05.html) | 코드에 직접 나오지 않음. scikit-learn `LinearRegression` 의 결과 |
| 최소제곱 해(절편) | $b = \bar{y} - w\bar{x}$ | [5.5절](ch05.html) | 같은 자리 |
| 선형회귀 모델(특성 $d$개) | $\hat{y} = \mathbf{w}\cdot\mathbf{x} + b$ | [5.6절](ch05.html) | Ch05 회귀 출력층 `Dense(1)` (활성화 없음) |
| 표본 전체의 예측 | $\hat{\mathbf{y}} = \mathbf{X}\mathbf{w} + b$ | [5.6절](ch05.html) | Ch03 3.2절 `x @ W + b` |
| 특성 $j$의 기울기 | $\dfrac{\partial L}{\partial w_j} = -\dfrac{2}{n}\sum_{i=1}^{n} x_j^{(i)}\bigl(y^{(i)} - \hat{y}^{(i)}\bigr)$ | [5.6절](ch05.html) | 같은 자리 |

## Ch06 경사하강법

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 갱신 규칙 | $w \leftarrow w - \eta\,\dfrac{\partial L}{\partial w}$ | [6.2절](ch06.html) | Ch03 3.4절 "조금씩 옮기는 것", Ch05 3절 optimizer와 학습률 |
| 갱신 규칙(벡터) | $\mathbf{w} \leftarrow \mathbf{w} - \eta\,\nabla L$ | [6.2절](ch06.html) | 같은 자리 |
| 학습률 $\eta$일 때 $w-3$ 의 변화 | $w_{\text{new}} - 3 = (1-2\eta)\,(w-3)$ | [6.3절](ch06.html) | Ch05 3절 학습률이 너무 작을 때와 클 때의 설명 |
| 선형회귀의 갱신 | $w \leftarrow w + \dfrac{2\eta}{n}\sum x^{(i)}\bigl(y^{(i)}-\hat{y}^{(i)}\bigr)$ | [6.4절](ch06.html) | Ch03 3.4절 가중치 갱신 |
| 편향의 갱신 | $b \leftarrow b + \dfrac{2\eta}{n}\sum \bigl(y^{(i)}-\hat{y}^{(i)}\bigr)$ | [6.4절](ch06.html) | 같은 자리 |
| 1 epoch의 step 수 | $\text{1 epoch의 step 수} = \left\lceil \dfrac{n}{B} \right\rceil$ | [6.5절](ch06.html) | Ch03 3.5절 step과 epoch, Ch05 4절 `batch_size` |
| 모멘텀의 속도 갱신 | $v \leftarrow \beta v + \dfrac{\partial L}{\partial w}$ | [6.7절](ch06.html) | Ch05 3절 optimizer(`'adam'` 이 모멘텀을 포함) |
| 모멘텀의 이동 | $w \leftarrow w - \eta\,v$ | [6.7절](ch06.html) | 같은 자리 |

## Ch07 로지스틱 회귀와 교차 엔트로피

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 시그모이드 | $\sigma(z) = \dfrac{1}{1+e^{-z}}$ | [7.1절](ch07.html) | Ch03 3.3절 `sigmoid` 활성화 |
| 로지스틱 회귀 | $\hat{y} = \sigma(\mathbf{w}\cdot\mathbf{x}+b)$ | [7.1절](ch07.html) | Ch04 4.4절 이진분류 출력층 `Dense(1, activation='sigmoid')` |
| 시그모이드의 중점 | $\sigma(0)=0.5$ | [7.2절](ch07.html) | Ch07 7.2절 임계값 0.5 |
| 시그모이드의 대칭 | $\sigma(-z) = 1-\sigma(z)$ | [7.2절](ch07.html) | 코드에 직접 나오지 않음 |
| 시그모이드의 미분 | $\sigma'(z) = \sigma(z)\bigl(1-\sigma(z)\bigr)$ | [7.2절](ch07.html) | 코드에 직접 나오지 않음. Ch03 3.4절 역전파의 계산 요소 |
| 로짓 | $\text{logit}(p) = \log\dfrac{p}{1-p}$ | [7.3절](ch07.html) | 코드에 직접 나오지 않음 |
| 로지스틱 회귀의 구조 | $\log\dfrac{\hat{y}}{1-\hat{y}} = \mathbf{w}\cdot\mathbf{x}+b$ | [7.3절](ch07.html) | 같은 자리 |
| 결정 경계 | $\hat{y}\ge0.5 \iff \mathbf{w}\cdot\mathbf{x}+b\ge0$ | [7.4절](ch07.html) | Ch07 7.2절 `(pred > 0.5).astype(int)` |
| 시그모이드와 MSE를 쓸 때의 기울기 | $\dfrac{\partial L}{\partial z} = 2(\hat{y}-y)\cdot\hat{y}(1-\hat{y})$ | [7.5절](ch07.html) | Ch05 2절에서 분류 손실로 MSE를 쓰지 않는 이유 |
| 이진 교차 엔트로피 | $L = -\bigl[\,y\log\hat{y} + (1-y)\log(1-\hat{y})\,\bigr]$ | [7.6절](ch07.html) | Ch05 2절 `loss='binary_crossentropy'` |
| 이진 교차 엔트로피의 기울기 | $\dfrac{\partial L}{\partial z}=\hat{y}-y$ | [7.6절](ch07.html) | 같은 자리 |
| 가중치의 기울기 | $\dfrac{\partial L}{\partial w_j}=(\hat{y}-y)\,x_j$ | [7.6절](ch07.html) | Ch03 3.4절 역전파 |
| 편향의 기울기 | $\dfrac{\partial L}{\partial b}=\hat{y}-y$ | [7.6절](ch07.html) | 같은 자리 |
| 소프트맥스 | $\hat{y}_k = \dfrac{e^{z_k}}{\sum_{m=1}^{K} e^{z_m}}$ | [7.7절](ch07.html) | Ch03 3.3절 `softmax`, Ch04 4.4절 다중분류 출력층 |
| 범주형 교차 엔트로피 | $L = -\sum_{k=1}^{K} y_k\log\hat{y}_k$ | [7.7절](ch07.html) | Ch05 2절 `loss='categorical_crossentropy'` |
| 정답 클래스 $c$만 남은 손실 | $L=-\log\hat{y}_c$ | [7.7절](ch07.html) | Ch05 2절 `loss='sparse_categorical_crossentropy'` |
| 소프트맥스 출력의 기울기 | $\dfrac{\partial L}{\partial z_k} = \hat{y}_k - y_k$ | [7.7절](ch07.html) | Ch03 3.4절 역전파의 출발점 |
| 노드 1개 소프트맥스의 출력 | $\hat{y}_1=\dfrac{e^{z_1}}{e^{z_1}}=1$ | [7.8절](ch07.html) | Ch03 3.3절 이진분류에 `softmax` 를 쓰면 안 된다는 경고 |

## Ch08 결정 트리와 앙상블

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 지니 불순도 | $G = 1 - \sum_{k=1}^{K} p_k^2$ | [8.2절](ch08.html) | Ch02 2.8절 트리 계열 모델의 기본 분할 기준 |
| 엔트로피 | $H = -\sum_{k=1}^{K} p_k \log_2 p_k$ | [8.2절](ch08.html) | 같은 자리 |
| 정보 이득 | $\text{정보 이득} = I(\text{부모}) - \sum_{c} \dfrac{n_c}{n}\, I(\text{자식}_c)$ | [8.3절](ch08.html) | 같은 자리 |
| 회귀 트리 잎의 예측 | $c = \bar{y}$ | [8.4절](ch08.html) | 코드에 직접 나오지 않음 |
| 회귀 트리 잎의 불순도 | $I = \dfrac{1}{m}\sum_{i=1}^{m} (y^{(i)} - \bar{y})^2 = \sigma_y^2$ | [8.4절](ch08.html) | 같은 자리 |
| 부트스트랩에서 뽑히지 않을 확률 | $(1 - 1/n)^n \to e^{-1} \approx 0.368$ | [8.6절](ch08.html) | Ch02 2.8절 `RandomForestClassifier` 의 부트스트랩 추출 |
| 독립인 오차를 평균한 분산 | $\mathrm{Var}(\bar{e}) = \dfrac{\sigma^2}{M}$ | [8.6절](ch08.html) | Ch02 2.8절 `n_estimators=100` 이 트리 100개를 평균하는 이유 |
| 오차가 상관된 경우의 분산 | $\sigma^2\left(\rho + \dfrac{1-\rho}{M}\right)$ | [8.6절](ch08.html) | 같은 자리 |
| 그래디언트 부스팅의 갱신 | $F_m = F_{m-1} + \eta\, h_m$ | [8.7절](ch08.html) | dl4aice에서 다루지 않음. 이름만 소개 |

## Ch09 과적합과 일반화

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 학습 오차 | $E_{\text{train}} = \dfrac{1}{n}\sum_{i=1}^{n}\bigl(y^{(i)} - \hat{y}^{(i)}\bigr)^2$ | [9.1절](ch09.html) | Ch06 6.2절 학습 곡선의 학습 손실 |
| 편향 | $\bar{\hat{y}} - f_0$ | [9.3절](ch09.html) | 코드에 직접 나오지 않음. Ch06 6.1절 과소적합의 설명 |
| 분산 | $\mathrm{Var}(\hat{y}) = \mathbb{E}\bigl[(\hat{y} - \bar{\hat{y}})^2\bigr]$ | [9.3절](ch09.html) | 코드에 직접 나오지 않음. Ch06 6.1절 과적합의 설명 |
| 오차의 분해 | $\mathbb{E}\bigl[(y - \hat{y})^2\bigr] = (\bar{\hat{y}} - f_0)^2 + \mathrm{Var}(\hat{y}) + \sigma^2$ | [9.3절](ch09.html) | 같은 자리 |
| k-겹 교차검증 점수의 평균 | $\bar{s} = \dfrac{1}{k}\sum_{j=1}^{k} s_j$ | [9.6절](ch09.html) | Ch05 5절 검증 데이터 분리와 같은 목적 |
| k-겹 교차검증 점수의 표준편차 | $\sigma_s = \sqrt{\dfrac{1}{k}\sum_{j=1}^{k}\bigl(s_j - \bar{s}\bigr)^2}$ | [9.6절](ch09.html) | 같은 자리 |
| 릿지(L2) 손실 | $L_{\text{ridge}} = \text{MSE} + \lambda\sum_{j=1}^{d} w_j^2$ | [9.7절](ch09.html) | Ch06 6.6절 과적합 대응과 같은 목적 |
| 라쏘(L1) 손실 | $L_{\text{lasso}} = \text{MSE} + \lambda\sum_{j=1}^{d} \lvert w_j\rvert$ | [9.7절](ch09.html) | 같은 자리 |
| L2 갱신식 | $w \leftarrow (1 - 2\eta\lambda)\,w - \eta\,\dfrac{\partial\,\text{MSE}}{\partial w}$ | [9.7절](ch09.html) | 같은 자리 |

## Ch10 평가지표의 정의와 해석

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 정확도 | $\text{정확도} = \dfrac{TP + TN}{TP + FN + FP + TN}$ | [10.2절](ch10.html) | Ch05 1절 `metrics=['accuracy']` |
| 정밀도 | $\text{정밀도} = \dfrac{TP}{TP+FP}$ | [10.4절](ch10.html) | Ch07 7.4절, 7.5절 `classification_report` |
| 재현율 | $\text{재현율} = \dfrac{TP}{TP+FN}$ | [10.4절](ch10.html) | 같은 자리 |
| F1 점수 | $F_1 = \dfrac{2}{\dfrac{1}{P}+\dfrac{1}{R}} = \dfrac{2PR}{P+R}$ | [10.5절](ch10.html) | Ch07 7.5절 f1-score |
| F1 점수(혼동행렬의 칸) | $F_1 = \dfrac{2\,TP}{2\,TP + FP + FN}$ | [10.5절](ch10.html) | 같은 자리 |
| 참양성률 | $\text{TPR} = \dfrac{TP}{TP+FN}$ | [10.6절](ch10.html) | 코드에 직접 나오지 않음. 재현율과 같은 값 |
| 거짓양성률 | $\text{FPR} = \dfrac{FP}{FP+TN}$ | [10.6절](ch10.html) | 코드에 직접 나오지 않음. Ch07 7.4절 임계값 조정과 연결 |
| macro 평균 | $\text{macro } F_1 = \dfrac{1}{K}\sum_{k=1}^{K} F_{1,k}$ | [10.7절](ch10.html) | Ch07 7.5절 `classification_report` 의 macro avg |
| weighted 평균 | $\text{weighted } F_1 = \sum_{k=1}^{K}\dfrac{n_k}{n}\,F_{1,k}$ | [10.7절](ch10.html) | 같은 자리의 weighted avg |
| 제곱근평균제곱오차 | $\text{RMSE}=\sqrt{\text{MSE}}$ | [10.8절](ch10.html) | Ch07 7.6절 회귀 지표 |
| 결정계수 | $R^2 = 1 - \dfrac{\sum_{i}(y^{(i)}-\hat{y}^{(i)})^2}{\sum_{i}(y^{(i)}-\bar{y})^2}$ | [10.8절](ch10.html) | Ch07 7.6절 `r2` |
| 결정계수(MSE로 쓴 꼴) | $R^2 = 1-\dfrac{\text{MSE}}{\sigma_y^2}$ | [10.8절](ch10.html) | 같은 자리 |

## Ch11 선형 모델에서 신경망으로

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 뉴런 | $z = \mathbf{w}\cdot\mathbf{x} + b,\quad a = f(z)$ | [11.1절](ch11.html) | Ch03 3.1절 뉴런 하나가 하는 일 |
| 활성화 함수 없는 2층의 합성 | $\hat{y}=\mathbf{W}^{[2]}\mathbf{W}^{[1]}\mathbf{x}+\mathbf{W}^{[2]}\mathbf{b}^{[1]}+\mathbf{b}^{[2]}$ | [11.3절](ch11.html) | Ch03 3.3절 활성화 함수가 필요한 이유 |
| ReLU | $\text{ReLU}(z)=\max(0,z)$ | [11.3절](ch11.html) | Ch03 3.3절 `relu` 활성화 |
| 순전파 | $\mathbf{z}^{[l]} = \mathbf{W}^{[l]}\mathbf{a}^{[l-1]} + \mathbf{b}^{[l]},\quad \mathbf{a}^{[l]} = f^{[l]}\bigl(\mathbf{z}^{[l]}\bigr)$ | [11.4절](ch11.html) | Ch03 3.4절 순전파, `model.predict` |
| 역전파의 연쇄법칙 | $\dfrac{\partial L}{\partial w^{[1]}}=\dfrac{\partial L}{\partial \hat{y}}\cdot\dfrac{\partial \hat{y}}{\partial z^{[2]}}\cdot\dfrac{\partial z^{[2]}}{\partial a^{[1]}}\cdot\dfrac{\partial a^{[1]}}{\partial z^{[1]}}\cdot\dfrac{\partial z^{[1]}}{\partial w^{[1]}}$ | [11.5절](ch11.html) | Ch03 3.4절 역전파. 수식 유도는 dl4aice의 시험 범위 밖 |
| 첫째 층 가중치의 기울기 | $\dfrac{\partial L}{\partial w^{[1]}}=(\hat{y}-y)\,w^{[2]}\,a^{[1]}(1-a^{[1]})\,x$ | [11.5절](ch11.html) | 같은 자리 |
| 둘째 층 가중치의 기울기 | $\dfrac{\partial L}{\partial w^{[2]}}=(\hat{y}-y)\,a^{[1]}$ | [11.5절](ch11.html) | 같은 자리 |
| Dense 층의 파라미터 수 | $\text{파라미터 수} = (\text{입력 수}+1)\times\text{노드 수}$ | [11.6절](ch11.html) | Ch04 4.5절 `model.summary()` 의 Param # |

## Ch12 층이 여럿인 신경망의 역전파

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 층 단위 순전파 | $\mathbf{z}^{[l]}=\mathbf{W}^{[l]}\mathbf{a}^{[l-1]}+\mathbf{b}^{[l]},\quad \mathbf{a}^{[l]}=f^{[l]}\bigl(\mathbf{z}^{[l]}\bigr),\quad \hat{y}=\mathbf{a}^{[L]}$ | [12.2절](ch12.html) | Ch03 3.4절 순전파, Ch04 4.5절 `model.summary()` 에서 층별 모양 |
| 오차 신호 | $\boldsymbol{\delta}^{[l]}=\dfrac{\partial L}{\partial\mathbf{z}^{[l]}},\quad \delta^{[l]}_j=\dfrac{\partial L}{\partial z^{[l]}_j}$ | [12.3절](ch12.html) | Ch03 3.4절 역전파가 층마다 구해 두는 값 |
| 출력층의 오차 신호 | $\boldsymbol{\delta}^{[L]}=\hat{y}-y$ (다중분류는 $\hat{\mathbf{y}}-\mathbf{y}$) | [12.3절](ch12.html) | Ch03 3.4절 역전파의 출발점. 짝은 이 부록 맨 아래 표 참고 |
| 앞 층 출력에 대한 기울기 | $\dfrac{\partial L}{\partial a^{[l]}_j}=\sum_{i=1}^{n_{l+1}}\delta^{[l+1]}_i\,W^{[l+1]}_{ij}$ | [12.4절](ch12.html) | 코드에 직접 나오지 않음 |
| 오차 신호를 한 층 앞으로(성분) | $\delta^{[l]}_j=\Bigl(\sum_{i=1}^{n_{l+1}}W^{[l+1]}_{ij}\,\delta^{[l+1]}_i\Bigr)f'\bigl(z^{[l]}_j\bigr)$ | [12.4절](ch12.html) | 코드에 직접 나오지 않음. Ch03 3.4절 역전파가 층을 거슬러 가는 계산 |
| 오차 신호를 한 층 앞으로(행렬) | $\boldsymbol{\delta}^{[l]}=\Bigl(\mathbf{W}^{[l+1]\top}\boldsymbol{\delta}^{[l+1]}\Bigr)\odot f'\bigl(\mathbf{z}^{[l]}\bigr)$ | [12.4절](ch12.html) | 같은 자리 |
| 가중치와 편향의 기울기(성분) | $\dfrac{\partial L}{\partial W^{[l]}_{ij}}=\delta^{[l]}_i\,a^{[l-1]}_j,\quad \dfrac{\partial L}{\partial b^{[l]}_i}=\delta^{[l]}_i$ | [12.5절](ch12.html) | Ch03 3.4절 가중치별 수정 방향 |
| 가중치와 편향의 기울기(행렬) | $\dfrac{\partial L}{\partial\mathbf{W}^{[l]}}=\boldsymbol{\delta}^{[l]}\,\mathbf{a}^{[l-1]\top},\quad \dfrac{\partial L}{\partial\mathbf{b}^{[l]}}=\boldsymbol{\delta}^{[l]}$ | [12.5절](ch12.html) | `fit` 이 내부에서 계산하는 기울기 |
| 미니배치의 평균 손실 | $L=\dfrac{1}{B}\sum_{s=1}^{B}L^{(s)}$ | [12.6절](ch12.html) | Ch05 4절 `batch_size` |
| 미니배치의 기울기 | $\dfrac{\partial L}{\partial\mathbf{W}^{[l]}}=\dfrac{1}{B}\sum_{s=1}^{B}\boldsymbol{\delta}^{[l](s)}\,\mathbf{a}^{[l-1](s)\top},\quad \dfrac{\partial L}{\partial\mathbf{b}^{[l]}}=\dfrac{1}{B}\sum_{s=1}^{B}\boldsymbol{\delta}^{[l](s)}$ | [12.6절](ch12.html) | 같은 자리 |
| 미니배치의 기울기(행렬 곱) | $\dfrac{\partial L}{\partial\mathbf{W}^{[l]}}=\dfrac{1}{B}\,\boldsymbol{\Delta}^{[l]}\mathbf{A}^{[l-1]\top}$ | [12.6절](ch12.html) | 같은 자리. $\boldsymbol{\Delta}^{[l]},\mathbf{A}^{[l-1]}$ 은 표본을 열로 쌓은 행렬 |
| 수치 미분 | $\dfrac{\partial L}{\partial p}\approx\dfrac{L(p+h)-L(p-h)}{2h}$ | [12.7절](ch12.html) | 코드에 직접 나오지 않음. 역전파 구현의 검산 |
| 시그모이드 층을 지나는 오차 신호의 상한 | $0.25^{k}\,\delta$ ($k$ 는 지난 층 수, 가중치 1, $f'$ 가 최댓값 0.25일 때) | [12.8절](ch12.html) | Ch03 3.3절 은닉층에 `relu` 를 쓰는 이유 |

## Ch13 신경망을 학습시키는 최적화

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 길쭉한 골짜기 손실 | $L(w_1,w_2)=\tfrac{1}{2}\bigl(w_1^2+100\,w_2^2\bigr)$ | [13.1절](ch13.html) | 코드에 직접 나오지 않음. Ch05 3절 optimizer가 필요한 이유 |
| 골짜기에서의 SGD 갱신 | $w_1 \leftarrow (1-\eta)\,w_1,\quad w_2 \leftarrow (1-100\,\eta)\,w_2$ | [13.1절](ch13.html) | 같은 자리 |
| 노드 하나의 가중합의 분산 | $\mathrm{Var}(z)=n_{\text{in}}\,\sigma_w^2\,q_{l-1}$ | [13.2절](ch13.html) | 코드에 직접 나오지 않음. 초기화 방법을 고르는 근거 |
| He 초기화 | $\sigma_w^2=\dfrac{2}{n_{\text{in}}}$ | [13.2절](ch13.html) | 코드에 직접 나오지 않음. ReLU 은닉층 |
| Glorot 초기화 | $\sigma_w^2=\dfrac{2}{n_{\text{in}}+n_{\text{out}}}$ | [13.2절](ch13.html) | 코드에 직접 나오지 않음 |
| 지수이동평균 | $v_t=\beta\,v_{t-1}+(1-\beta)\,g_t,\quad v_t=(1-\beta)\sum_{k=1}^{t}\beta^{\,t-k}\,g_k$ | [13.3절](ch13.html) | 코드에 직접 나오지 않음. 모멘텀과 Adam의 바탕 |
| 모멘텀의 갱신 | $v \leftarrow \beta\,v + (1-\beta)\,g,\quad w \leftarrow w - \eta\,v$ | [13.3절](ch13.html) | Ch05 3절 optimizer(`'adam'` 이 모멘텀을 포함) |
| RMSProp의 갱신 | $s \leftarrow \rho\,s + (1-\rho)\,g^2,\quad w \leftarrow w - \eta\,\dfrac{g}{\sqrt{s}+\epsilon}$ | [13.4절](ch13.html) | 같은 자리 |
| Adam의 1차·2차 모멘트 | $m_t=\beta_1 m_{t-1}+(1-\beta_1)\,g_t,\quad v_t=\beta_2 v_{t-1}+(1-\beta_2)\,g_t^2$ | [13.5절](ch13.html) | Ch05 3절 `optimizer='adam'` |
| Adam의 편향 보정 | $\hat{m}_t=\dfrac{m_t}{1-\beta_1^{\,t}},\quad \hat{v}_t=\dfrac{v_t}{1-\beta_2^{\,t}}$ | [13.5절](ch13.html) | 같은 자리 |
| Adam의 갱신 | $w\leftarrow w-\eta\,\dfrac{\hat{m}_t}{\sqrt{\hat{v}_t}+\epsilon}$ | [13.5절](ch13.html) | Ch05 3절 `Adam(learning_rate=0.001)` |
| 보정 전 1차 모멘트의 기댓값 | $E[m_t]=(1-\beta_1^{\,t})\,\mu$ | [13.5절](ch13.html) | 코드에 직접 나오지 않음. 편향 보정이 필요한 이유 |
| 미니배치 기울기의 표준편차 | $\dfrac{\sigma}{\sqrt{B}}$ ($\sigma$ 는 표본 하나의 기울기의 표준편차) | [13.6절](ch13.html) | Ch05 4절 `batch_size` |

## Ch14 신경망의 과적합 대응: 드롭아웃, 배치 정규화, 조기 종료

| 이름 | 식 | 나오는 곳 | dl4aice에서 쓰이는 자리 |
|---|---|---|---|
| 드롭아웃(학습 때) | $\tilde{a}_j = \dfrac{a_j\, r_j}{1-p},\quad r_j \sim \text{Bernoulli}(1-p)$ | [14.2절](ch14.html) | Ch06 6.3절 `Dropout(p)` |
| 드롭아웃 출력의 기댓값 | $\mathbb{E}[\tilde{a}_j] = a_j$ | [14.2절](ch14.html) | 같은 자리. 예측 때 끄지 않고 그대로 쓰는 이유 |
| 드롭아웃 출력의 분산 | $\mathrm{Var}(\tilde{a}_j) = a_j^2\,\dfrac{p}{1-p}$ | [14.2절](ch14.html) | 코드에 직접 나오지 않음. 비율 $p$ 를 너무 키우지 않는 이유 |
| 미니배치의 평균과 분산 | $\mu_B = \dfrac{1}{B}\sum_{i=1}^{B} z^{(i)},\quad \sigma_B^2 = \dfrac{1}{B}\sum_{i=1}^{B}\bigl(z^{(i)}-\mu_B\bigr)^2$ | [14.3절](ch14.html) | Ch04 4.6절 `BatchNormalization` |
| 배치 정규화의 계산 | $\hat{z}^{(i)} = \dfrac{z^{(i)}-\mu_B}{\sqrt{\sigma_B^2+\epsilon}},\quad y^{(i)} = \gamma\,\hat{z}^{(i)} + \beta_{\text{bn}}$ | [14.3절](ch14.html) | 같은 자리 |
| 이동평균의 갱신 | $\mu_{\text{mov}} \leftarrow m\,\mu_{\text{mov}} + (1-m)\,\mu_B,\quad \sigma_{\text{mov}}^2 \leftarrow m\,\sigma_{\text{mov}}^2 + (1-m)\,\sigma_B^2$ | [14.3절](ch14.html) | 같은 자리. 학습 중에 쌓아 두었다가 예측에서 사용 |
| 배치 정규화의 예측 때 계산 | $y = \gamma\,\dfrac{z-\mu_{\text{mov}}}{\sqrt{\sigma_{\text{mov}}^2+\epsilon}} + \beta_{\text{bn}}$ | [14.3절](ch14.html) | 같은 자리 |
| 배치 정규화 층의 파라미터 수 | $4\times\text{노드 수}$ (학습되는 $\gamma,\beta_{\text{bn}}$ 2개와 학습되지 않는 이동평균·이동분산 2개) | [14.3절](ch14.html) | Ch04 4.6절 `model.summary()` 의 Param # |
| 조기 종료의 중단 시점 | $\text{중단 epoch} = \text{가장 좋았던 epoch} + \text{patience}$ | [14.4절](ch14.html) | Ch06 6.4절 `EarlyStopping(patience=...)` |
| 신경망의 L2 손실 | $L_{\text{total}} = L + \lambda\sum_{l}\sum_{j,k}\bigl(W^{[l]}_{jk}\bigr)^2$ | [14.5절](ch14.html) | dl4aice에서 쓰지 않음 |
| 신경망의 L2 갱신식 | $\mathbf{W}^{[l]} \leftarrow (1-2\eta\lambda)\,\mathbf{W}^{[l]} - \eta\,\boldsymbol{\delta}^{[l]}\mathbf{a}^{[l-1]\top}$ | [14.5절](ch14.html) | 같은 자리 |
| 2차 손실에서 $t$ 걸음 뒤의 가중치 | $w_t = w^*\bigl(1-(1-\eta h)^t\bigr)$ | [14.5절](ch14.html) | 코드에 직접 나오지 않음. 조기 종료와 L2 규제의 관계 |
| 같은 가중치에 해당하는 $\lambda$ | $\lambda = \dfrac{h\,(1-\eta h)^t}{2\,\bigl(1-(1-\eta h)^t\bigr)}$ | [14.5절](ch14.html) | 같은 자리 |

## 문제 유형별 출력층과 손실

출력층의 노드 수와 활성화 함수, 손실 식, Keras의 `loss` 이름은 문제 유형에 따라 짝으로 정해집니다. 짝이 맞으면 출력 $z$ 에 대한 손실의 기울기가 모두 예측에서 정답을 뺀 값이 됩니다([11.7절](ch11.html)). 회귀는 MSE의 계수 2가 남습니다.

PyTorch의 분류 손실은 출력층의 활성화를 손실 안에서 함께 계산하므로, 모델의 출력층에는 시그모이드나 소프트맥스를 넣지 않고 $z$ 를 그대로 내보냅니다. 표의 "출력층" 열은 Keras 기준입니다. 코드로 본 대응은 [부록 C](pytorch.html)에 있습니다.

| 문제 유형 | 출력층 | 손실 식 | Keras의 `loss` | PyTorch의 손실 | $\partial L/\partial z$ | 설명한 곳 |
|---|---|---|---|---|---|---|
| 회귀 | 노드 1개, 활성화 없음 | $\dfrac{1}{n}\sum\bigl(y^{(i)}-\hat{y}^{(i)}\bigr)^2$ | `'mse'` | `nn.MSELoss()` | $2(\hat{y}-y)$ | [5.3절](ch05.html), [5.6절](ch05.html) |
| 이진분류 | 노드 1개, 시그모이드 | $-\bigl[\,y\log\hat{y} + (1-y)\log(1-\hat{y})\,\bigr]$ | `'binary_crossentropy'` | `nn.BCEWithLogitsLoss()` | $\hat{y}-y$ | [7.6절](ch07.html) |
| 다중분류(원-핫 라벨) | 노드 $K$개, 소프트맥스 | $-\sum_{k=1}^{K} y_k\log\hat{y}_k$ | `'categorical_crossentropy'` | `nn.CrossEntropyLoss()` (확률 형태의 정답) | $\hat{y}_k-y_k$ | [7.7절](ch07.html) |
| 다중분류(정수 라벨) | 노드 $K$개, 소프트맥스 | $-\log\hat{y}_c$ ($c$는 정답 클래스) | `'sparse_categorical_crossentropy'` | `nn.CrossEntropyLoss()` | $\hat{y}_k-y_k$ | [7.8절](ch07.html) |

$\partial L/\partial z$ 는 [12.3절](ch12.html)에서 오차 신호 $\boldsymbol{\delta}^{[L]}$ 이라고 부르는 값이며, 역전파는 여기서 시작합니다. Ch12는 세 경우 모두 $\boldsymbol{\delta}^{[L]}=\hat{y}-y$ 로 서술합니다(다중분류는 길이 $K$ 인 벡터 $\hat{\mathbf{y}}-\mathbf{y}$). 회귀는 손실을 $\tfrac12(\hat{y}-y)^2$ 으로 둘 때 그렇게 되고, 위 표처럼 $\tfrac12$ 없이 쓰면 $2(\hat{y}-y)$ 로 상수 2가 곱해질 뿐 나머지 계산은 같습니다. 분류에서는 활성화 함수의 미분이 교차 엔트로피의 $\log$ 미분과 약분되고, 회귀에서는 항등 함수의 미분이 1이기 때문입니다.

원-핫 라벨과 정수 라벨은 정답을 적는 형태만 다르고 같은 손실 값을 계산합니다. 이진분류 출력층에 노드 1개짜리 소프트맥스를 쓰면 출력이 항상 1이 되므로 쓰지 않습니다([11.7절](ch11.html)).
