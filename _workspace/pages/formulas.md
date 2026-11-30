---
title: "부록 A. 수식과 기호 정리"
---

# 부록 A. 수식과 기호 정리

이 부록은 본문에 나온 기호와 식을 한곳에 모은 것입니다. 첫 절은 모든 챕터가 같은 뜻으로 쓰는 공통 표기이고, 이어지는 절은 Ch02부터 Ch11까지 챕터별로 식을 정리한 표입니다. 각 표에서 "나오는 곳"은 식을 처음 설명하는 절이고, "dl4aice에서 쓰이는 자리"는 이 식이 dl4aice의 코드나 설명에서 어느 부분에 해당하는지를 적은 것입니다. dl4aice에서 직접 쓰이지 않는 식은 그렇게 적었습니다.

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
| 층 번호 | $z^{[l]}$, $\mathbf{a}^{[l]}$ | Ch11에서만 쓰며 위첨자의 대괄호는 층 번호입니다 |
| 파라미터 전체 | $\theta$ | Ch01에서 모델 $\hat{y}=f(\mathbf{x};\theta)$ 의 파라미터를 통틀어 부르는 기호입니다 |

통계의 편향-분산에서 말하는 편향과 모델 파라미터인 편향 $b$ 는 다른 개념입니다. Ch09에서 둘을 구분합니다. 정규화는 regularization의 뜻으로만 쓰고, 값을 0과 1 사이에 놓는 변환은 "정규화(MinMax 스케일링)"이라고 풀어 씁니다.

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

## 문제 유형별 출력층과 손실

출력층의 노드 수와 활성화 함수, 손실 식, Keras의 `loss` 이름은 문제 유형에 따라 짝으로 정해집니다. 짝이 맞으면 출력 $z$ 에 대한 손실의 기울기가 모두 예측에서 정답을 뺀 값이 됩니다([11.7절](ch11.html)). 회귀는 MSE의 계수 2가 남습니다.

| 문제 유형 | 출력층 | 손실 식 | Keras의 `loss` | $\partial L/\partial z$ | 설명한 곳 |
|---|---|---|---|---|---|
| 회귀 | 노드 1개, 활성화 없음 | $\dfrac{1}{n}\sum\bigl(y^{(i)}-\hat{y}^{(i)}\bigr)^2$ | `'mse'` | $2(\hat{y}-y)$ | [5.3절](ch05.html), [5.6절](ch05.html) |
| 이진분류 | 노드 1개, 시그모이드 | $-\bigl[\,y\log\hat{y} + (1-y)\log(1-\hat{y})\,\bigr]$ | `'binary_crossentropy'` | $\hat{y}-y$ | [7.6절](ch07.html) |
| 다중분류(원-핫 라벨) | 노드 $K$개, 소프트맥스 | $-\sum_{k=1}^{K} y_k\log\hat{y}_k$ | `'categorical_crossentropy'` | $\hat{y}_k-y_k$ | [7.7절](ch07.html) |
| 다중분류(정수 라벨) | 노드 $K$개, 소프트맥스 | $-\log\hat{y}_c$ ($c$는 정답 클래스) | `'sparse_categorical_crossentropy'` | $\hat{y}_k-y_k$ | [7.8절](ch07.html) |

원-핫 라벨과 정수 라벨은 정답을 적는 형태만 다르고 같은 손실 값을 계산합니다. 이진분류 출력층에 노드 1개짜리 소프트맥스를 쓰면 출력이 항상 1이 되므로 쓰지 않습니다([11.7절](ch11.html)).
