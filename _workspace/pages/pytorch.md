---
title: "부록 C. Keras 코드와 PyTorch 코드 대응"
---

# 부록 C. Keras 코드와 PyTorch 코드 대응

AICE Associate 시험은 TensorFlow의 Keras로 답안을 작성합니다. 한편 연구와 실무에서는 PyTorch를 쓰는 곳이 많습니다. 두 프레임워크는 같은 계산을 다른 문법으로 적은 것이므로, 시험에서 쓰는 Keras 코드는 모두 PyTorch 코드로 옮길 수 있습니다. 이 페이지는 dl4aice에서 익히는 Keras 코드를 주제별로 놓고, 같은 일을 하는 PyTorch 코드를 옆에 나란히 보여 줍니다.

시험 답안은 Keras로 작성해야 합니다. 이 페이지의 PyTorch 코드는 시험 이후를 위한 참고 자료이며, 시험 범위가 아닙니다. 페이지 위쪽의 단추로 두 코드를 나란히 보거나 한쪽만 볼 수 있습니다.

모든 코드는 실제로 실행해 확인했습니다. 코드 블록 오른쪽 위의 단추로 코드를 복사할 수 있습니다. 위에서부터 차례로 실행하는 것을 전제로 하므로, 뒤의 코드는 앞에서 만든 변수를 그대로 씁니다. 두 프레임워크는 가중치의 초깃값과 난수가 서로 달라서 손실과 정확도의 숫자는 같지 않고 비슷한 수준으로 나옵니다.

## 먼저 알아 둘 차이 네 가지

| | Keras | PyTorch |
|---|---|---|
| 학습 | `model.fit(...)` 한 줄이 반복을 대신 돌린다 | 반복문을 직접 쓴다: 예측, 손실, 기울기, 갱신을 한 줄씩 |
| 출력층과 손실 | 출력층에 `sigmoid`·`softmax`를 넣고 손실 이름을 고른다 | 출력층에는 활성화를 넣지 않고(로짓을 그대로 내보내고) 손실 함수가 시그모이드·소프트맥스까지 함께 계산한다 |
| 데이터 | numpy 배열을 그대로 `fit`에 넣는다 | `Tensor`로 바꾸고 `DataLoader`가 미니배치로 잘라 준다 |
| 학습과 예측의 구분 | `fit`과 `predict`가 알아서 구분한다 | `model.train()`과 `model.eval()`을 직접 부른다 |

이 네 가지를 알면 나머지는 이름만 다릅니다. PyTorch의 학습 반복문은 [Ch06](ch06.html)의 갱신 규칙과 [Ch12](ch12.html)의 역전파를 그대로 적은 것이어서, 이 교재에서 손으로 계산한 순서(순전파, 손실, 기울기, 갱신)가 코드에 한 줄씩 드러납니다.

## 이름 대응표

| 하는 일 | Keras | PyTorch | 이 교재에서 다룬 곳 |
|---|---|---|---|
| 층을 차례로 쌓기 | `Sequential()` | `nn.Sequential(...)` | [Ch11](ch11.html) 11.4절 |
| 완전연결 층 | `Dense(64)` | `nn.Linear(앞 층 노드 수, 64)` | [Ch11](ch11.html) 11.6절 |
| 활성화 | `activation='relu'` | `nn.ReLU()` 를 층으로 따로 둔다 | [Ch11](ch11.html) 11.3절 |
| 드롭아웃 | `Dropout(0.3)` | `nn.Dropout(0.3)` | [Ch14](ch14.html) 14.2절 |
| 배치 정규화 | `BatchNormalization()` | `nn.BatchNorm1d(노드 수)` | [Ch14](ch14.html) 14.3절 |
| 회귀 손실 | `loss='mse'` | `nn.MSELoss()` | [Ch05](ch05.html) 5.3절 |
| 이진분류 손실 | `sigmoid` + `'binary_crossentropy'` | 로짓 + `nn.BCEWithLogitsLoss()` | [Ch07](ch07.html) 7.6절 |
| 다중분류 손실 | `softmax` + `'sparse_categorical_crossentropy'` | 로짓 + `nn.CrossEntropyLoss()` | [Ch07](ch07.html) 7.7절 |
| 최적화 | `optimizer='adam'` | `torch.optim.Adam(model.parameters())` | [Ch13](ch13.html) 13.5절 |
| 한 번 갱신 | `fit` 안에서 자동 | `loss.backward()` 다음 `optimizer.step()` | [Ch06](ch06.html) 6.2절, [Ch12](ch12.html) 12.5절 |
| 조기 종료 | `EarlyStopping(patience=5)` | 반복문 안에 직접 쓴다 | [Ch14](ch14.html) 14.4절 |
| 예측 | `model.predict(X)` | `model.eval()` 뒤 `torch.no_grad()` 안에서 `model(X)` | [Ch10](ch10.html) 10.5절 |

## 1. 데이터 준비

두 쪽 모두 전처리는 pandas와 scikit-learn으로 똑같이 합니다. 달라지는 것은 모델에 넣기 직전입니다.

:::pair 분리와 스케일링까지는 같고, 모델에 넣는 형태가 다르다
```keras
import numpy as np
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X, y = make_classification(n_samples=1000, n_features=20,
                           n_informative=8, random_state=42)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# Keras는 numpy 배열을 그대로 받습니다
print("X_train 모양:", X_train.shape, "/ y_train 모양:", y_train.shape)
```
```pytorch
import numpy as np
import torch
from torch import nn
from torch.utils.data import TensorDataset, DataLoader
from sklearn.datasets import make_classification
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

X, y = make_classification(n_samples=1000, n_features=20,
                           n_informative=8, random_state=42)
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.3, random_state=42, stratify=y)

scaler = StandardScaler()
X_train = scaler.fit_transform(X_train)
X_test = scaler.transform(X_test)

# PyTorch는 Tensor로 바꿔서 넣습니다 (실수는 float32)
X_train_t = torch.tensor(X_train, dtype=torch.float32)
y_train_t = torch.tensor(y_train, dtype=torch.float32).reshape(-1, 1)
X_test_t = torch.tensor(X_test, dtype=torch.float32)
y_test_t = torch.tensor(y_test, dtype=torch.float32).reshape(-1, 1)

# DataLoader가 batch_size만큼 잘라서 내줍니다
train_loader = DataLoader(TensorDataset(X_train_t, y_train_t),
                          batch_size=32, shuffle=True)
print("X_train_t 모양:", tuple(X_train_t.shape),
      "/ y_train_t 모양:", tuple(y_train_t.shape))
```
- Keras의 `fit(batch_size=32)`가 하는 일(미니배치로 자르고 epoch마다 섞기)을 PyTorch에서는 `DataLoader`가 맡습니다. `fit`은 기본으로 섞지만 `DataLoader`는 `shuffle=True`를 적어야 섞습니다. 미니배치는 [Ch06](ch06.html) 6.5절에서 다뤘습니다.
- 이진분류의 정답은 출력과 모양이 같아야 해서 `reshape(-1, 1)`로 `(N, 1)`로 맞춥니다. dl4aice Ch02 2.10에서 다룬 `(N,)`과 `(N, 1)`의 차이가 여기서도 그대로 문제가 됩니다.
:::

## 2. 모델 만들기

:::pair 층 쌓기: Dense와 Linear
```keras
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Input, Dense

tf.random.set_seed(42)

model = Sequential()
model.add(Input(shape=(20,)))
model.add(Dense(64, activation='relu'))
model.add(Dense(32, activation='relu'))
model.add(Dense(1, activation='sigmoid'))

print("파라미터 수:", model.count_params())
```
```pytorch
torch.manual_seed(42)

model = nn.Sequential(
    nn.Linear(20, 64),
    nn.ReLU(),
    nn.Linear(64, 32),
    nn.ReLU(),
    nn.Linear(32, 1),      # 시그모이드를 넣지 않습니다
)

print("파라미터 수:", sum(p.numel() for p in model.parameters()))
```
- 두 쪽 모두 파라미터 수 3,457이 출력됩니다. $(20+1)\times 64 + (64+1)\times 32 + (32+1)\times 1 = 3457$ 이며, 세는 방법은 [Ch11](ch11.html) 11.6절과 같습니다.
- `Dense(64)`는 앞 층의 노드 수를 스스로 알아내지만 `nn.Linear(20, 64)`는 들어오는 수와 나가는 수를 모두 적습니다.
- 활성화 함수는 Keras에서 층의 인자이고, PyTorch에서는 `nn.ReLU()`라는 별도의 층입니다.
- PyTorch 모델의 마지막에 시그모이드가 없는 이유는 3절에서 설명합니다.
:::

## 3. 컴파일과 학습

Keras의 `compile`과 `fit` 두 줄이 PyTorch에서는 손실 함수와 최적화 객체를 만들고 반복문을 쓰는 것으로 바뀝니다.

:::pair compile과 fit, 그리고 직접 쓰는 학습 반복문
```keras
model.compile(optimizer='adam',
              loss='binary_crossentropy',
              metrics=['accuracy'])

history = model.fit(X_train, y_train,
                    epochs=10, batch_size=32,
                    validation_split=0.2, verbose=0)

print(f"마지막 epoch의 학습 손실 {history.history['loss'][-1]:.3f}, "
      f"검증 손실 {history.history['val_loss'][-1]:.3f}")
```
```pytorch
loss_fn = nn.BCEWithLogitsLoss()               # 시그모이드 + 이진 교차 엔트로피
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)

# validation_split=0.2 에 해당: 학습 데이터의 뒤 20%를 검증용으로 뗍니다
n_val = int(len(X_train_t) * 0.2)
X_tr, y_tr = X_train_t[:-n_val], y_train_t[:-n_val]
X_val, y_val = X_train_t[-n_val:], y_train_t[-n_val:]
loader = DataLoader(TensorDataset(X_tr, y_tr), batch_size=32, shuffle=True)

for epoch in range(10):
    model.train()                              # 학습 모드
    for xb, yb in loader:                      # 미니배치 하나 = 1 step
        logits = model(xb)                     # 순전파
        loss = loss_fn(logits, yb)             # 손실
        optimizer.zero_grad()                  # 지난 step의 기울기 지우기
        loss.backward()                        # 역전파: 기울기 계산
        optimizer.step()                       # 갱신

    model.eval()                               # 예측 모드
    with torch.no_grad():
        val_loss = loss_fn(model(X_val), y_val).item()

print(f"마지막 미니배치의 학습 손실 {loss.item():.3f}, "
      f"검증 손실 {val_loss:.3f}")
```
- 반복문 안의 다섯 줄이 `fit`이 대신 해 주던 일입니다. 순전파, 손실 계산, 역전파, 갱신의 순서는 [Ch12](ch12.html) 12.5절의 손계산 순서와 같고, `optimizer.step()`이 [Ch13](ch13.html) 13.5절의 Adam 갱신식을 실행합니다.
- `optimizer.zero_grad()`를 빼면 기울기가 step마다 더해져 쌓입니다. PyTorch를 처음 쓸 때 가장 자주 빠뜨리는 줄입니다.
- Keras의 `validation_split`은 섞기 전 데이터의 뒤쪽을 떼어 냅니다. 오른쪽 코드도 같은 방식으로 뒤 20%를 뗐습니다.
- `nn.BCEWithLogitsLoss`는 로짓 $z$를 받아 안에서 시그모이드를 적용한 뒤 이진 교차 엔트로피를 계산합니다. 그래서 모델의 마지막 층에 시그모이드를 넣지 않습니다. 둘을 합쳐 계산하면 $\hat{y}$가 0이나 1에 아주 가까울 때 $\log 0$이 나오는 문제를 피할 수 있습니다. 손실의 식은 [Ch07](ch07.html) 7.6절과 같습니다.
:::

## 4. 평가와 예측

:::pair evaluate, predict와 그에 해당하는 코드
```keras
loss, acc = model.evaluate(X_test, y_test, verbose=0)

pred = model.predict(X_test, verbose=0)        # 확률, 모양 (N, 1)
y_pred = (pred > 0.5).astype(int).flatten()    # 0 또는 1

print(f"테스트 정확도 {acc:.3f} / 앞 5개 예측 {y_pred[:5]}")
```
```pytorch
model.eval()
with torch.no_grad():                          # 기울기를 계산하지 않습니다
    logits = model(X_test_t)
    loss = loss_fn(logits, y_test_t).item()
    prob = torch.sigmoid(logits)               # 로짓을 확률로

y_pred = (prob > 0.5).int().flatten().numpy()  # 0 또는 1
acc = (y_pred == y_test).mean()

print(f"테스트 정확도 {acc:.3f} / 앞 5개 예측 {y_pred[:5]}")
```
- Keras 모델은 확률을 내놓고, 이 PyTorch 모델은 로짓을 내놓습니다. 확률이 필요하면 `torch.sigmoid`를 한 번 적용합니다. 확률 0.5는 로짓 0과 같으므로 `logits > 0`으로 판정해도 결과가 같습니다([Ch07](ch07.html) 7.4절).
- `torch.no_grad()`는 예측할 때 기울기 계산에 필요한 기록을 남기지 않게 해서 메모리와 시간을 아낍니다.
- 예측 결과로 `classification_report`나 `confusion_matrix`를 쓰는 부분은 두 쪽이 완전히 같습니다. `y_pred`가 numpy 배열이기만 하면 됩니다.
:::

## 5. 문제 유형에 따라 바뀌는 곳

출력층과 손실의 짝은 [Ch11](ch11.html) 11.7절의 표와 같습니다. PyTorch에서는 세 경우 모두 출력층에 활성화를 넣지 않는다는 점만 다릅니다.

| 유형 | Keras 출력층과 손실 | PyTorch 출력층과 손실 | 정답의 형태 (PyTorch) |
|---|---|---|---|
| 회귀 | `Dense(1)` + `'mse'` | `nn.Linear(n, 1)` + `nn.MSELoss()` | `float32`, 모양 `(N, 1)` |
| 이진분류 | `Dense(1, 'sigmoid')` + `'binary_crossentropy'` | `nn.Linear(n, 1)` + `nn.BCEWithLogitsLoss()` | `float32`, 모양 `(N, 1)` |
| 다중분류 | `Dense(K, 'softmax')` + `'sparse_categorical_crossentropy'` | `nn.Linear(n, K)` + `nn.CrossEntropyLoss()` | 정수(`long`), 모양 `(N,)` |

:::pair 다중분류: softmax와 CrossEntropyLoss
```keras
rng = np.random.default_rng(42)
X3 = rng.normal(size=(300, 4)).astype('float32')
y3 = rng.integers(0, 3, size=300)              # 정수 라벨 0, 1, 2

model3 = Sequential()
model3.add(Input(shape=(4,)))
model3.add(Dense(16, activation='relu'))
model3.add(Dense(3, activation='softmax'))     # 클래스 수만큼, softmax

model3.compile(optimizer='adam',
               loss='sparse_categorical_crossentropy',
               metrics=['accuracy'])
model3.fit(X3, y3, epochs=3, batch_size=32, verbose=0)

pred3 = model3.predict(X3, verbose=0)          # 모양 (300, 3), 행의 합 1
y_pred3 = np.argmax(pred3, axis=1)
print("예측 모양:", pred3.shape, "/ 앞 5개 예측 클래스:", y_pred3[:5])
```
```pytorch
rng = np.random.default_rng(42)
X3 = torch.tensor(rng.normal(size=(300, 4)), dtype=torch.float32)
y3 = torch.tensor(rng.integers(0, 3, size=300), dtype=torch.long)  # 정수 라벨

model3 = nn.Sequential(
    nn.Linear(4, 16),
    nn.ReLU(),
    nn.Linear(16, 3),                          # 클래스 수만큼, 소프트맥스 없음
)
loss_fn3 = nn.CrossEntropyLoss()               # 소프트맥스 + 교차 엔트로피
optimizer3 = torch.optim.Adam(model3.parameters())

for epoch in range(3):
    for xb, yb in DataLoader(TensorDataset(X3, y3), batch_size=32, shuffle=True):
        loss = loss_fn3(model3(xb), yb)
        optimizer3.zero_grad()
        loss.backward()
        optimizer3.step()

model3.eval()
with torch.no_grad():
    logits3 = model3(X3)                       # 모양 (300, 3)
y_pred3 = torch.argmax(logits3, dim=1).numpy()
print("출력 모양:", tuple(logits3.shape),
      "/ 앞 5개 예측 클래스:", y_pred3[:5])
```
- `nn.CrossEntropyLoss`는 정수 라벨을 받으므로 Keras의 `sparse_categorical_crossentropy`에 해당합니다. 정답은 `long` 정수여야 하고 모양은 `(N,)`입니다. 이진분류 때와 달리 `(N, 1)`로 바꾸지 않습니다.
- 소프트맥스는 값의 크기 순서를 바꾸지 않으므로 로짓에 바로 `argmax`를 써도 예측 클래스는 같습니다. 확률이 필요할 때만 `torch.softmax(logits3, dim=1)`을 씁니다. 소프트맥스는 [Ch07](ch07.html) 7.7절에서 다뤘습니다.
:::

:::pair 회귀: 출력 1개, 활성화 없음
```keras
Xr = rng.normal(size=(200, 3)).astype('float32')
yr = (Xr @ np.array([1.5, -2.0, 0.5]) + 3.0).astype('float32')

model_r = Sequential()
model_r.add(Input(shape=(3,)))
model_r.add(Dense(16, activation='relu'))
model_r.add(Dense(1))                          # 활성화 없음

model_r.compile(optimizer='adam', loss='mse', metrics=['mae'])
model_r.fit(Xr, yr, epochs=5, batch_size=32, verbose=0)

pred_r = model_r.predict(Xr, verbose=0).flatten()
print("예측 모양:", pred_r.shape)
```
```pytorch
Xr = torch.tensor(rng.normal(size=(200, 3)), dtype=torch.float32)
yr = (Xr @ torch.tensor([1.5, -2.0, 0.5]) + 3.0).reshape(-1, 1)

model_r = nn.Sequential(
    nn.Linear(3, 16),
    nn.ReLU(),
    nn.Linear(16, 1),                          # 활성화 없음
)
loss_fn_r = nn.MSELoss()
optimizer_r = torch.optim.Adam(model_r.parameters())

for epoch in range(5):
    for xb, yb in DataLoader(TensorDataset(Xr, yr), batch_size=32, shuffle=True):
        loss = loss_fn_r(model_r(xb), yb)
        optimizer_r.zero_grad()
        loss.backward()
        optimizer_r.step()

model_r.eval()
with torch.no_grad():
    pred_r = model_r(Xr).flatten().numpy()
print("예측 모양:", pred_r.shape)
```
- 회귀는 두 쪽이 가장 비슷합니다. 출력 노드 1개에 활성화가 없고 손실은 평균제곱오차입니다([Ch05](ch05.html) 5.3절).
- PyTorch에서는 정답을 `(N, 1)`로 맞추는 것을 잊지 않습니다. 예측이 `(N, 1)`이고 정답이 `(N,)`이면 오류 없이 `(N, N)`으로 넓혀 계산해 버려서 손실이 줄지 않습니다.
:::

## 6. 드롭아웃과 배치 정규화

:::pair Dropout, BatchNormalization과 학습·예측 모드
```keras
from tensorflow.keras.layers import Dropout, BatchNormalization

model_d = Sequential()
model_d.add(Input(shape=(20,)))
model_d.add(Dense(64, activation='relu'))
model_d.add(BatchNormalization())
model_d.add(Dropout(0.3))
model_d.add(Dense(1, activation='sigmoid'))

# fit 은 학습 모드, predict 와 evaluate 는 예측 모드로 알아서 동작합니다
print("Param # 합계:", model_d.count_params())
```
```pytorch
model_d = nn.Sequential(
    nn.Linear(20, 64),
    nn.ReLU(),
    nn.BatchNorm1d(64),
    nn.Dropout(0.3),
    nn.Linear(64, 1),
)

model_d.train()   # 학습 모드: 드롭아웃이 노드를 끄고, 배치 통계를 씁니다
model_d.eval()    # 예측 모드: 드롭아웃이 꺼지고, 이동평균을 씁니다

learned = sum(p.numel() for p in model_d.parameters())
kept = sum(b.numel() for b in model_d[2].buffers()
           if b.dtype == torch.float32)
print("학습되는 파라미터:", learned,
      "/ 학습되지 않는 이동평균·이동분산:", kept)
```
- `Dropout(0.3)`의 0.3은 두 쪽 모두 끄는 비율 $p$이고, 남은 값에 $1/(1-p)$를 곱하는 방식도 같습니다([Ch14](ch14.html) 14.2절).
- `model.eval()`을 부르지 않고 예측하면 드롭아웃이 켜진 채로 계산되어 같은 입력에도 결과가 매번 달라집니다. Keras에서는 일어나지 않는 실수입니다.
- 출력되는 숫자가 다릅니다. Keras는 1,665를 출력합니다(Dense 1,344 + 배치 정규화 256 + Dense 65). PyTorch는 학습되는 파라미터 1,537(Linear 1,344 + 배치 정규화 128 + Linear 65)과, 학습되지 않는 이동평균·이동분산 128을 따로 출력합니다. Keras의 256은 이 128과 128을 더한 값이므로 두 모델의 전체 파라미터 수는 같습니다([Ch14](ch14.html) 14.3절).
- 배치 정규화의 `momentum`은 뜻이 반대입니다. Keras의 기본값 0.99는 이전 이동평균에 곱하는 비율이고, PyTorch의 기본값 0.1은 새 배치 통계에 곱하는 비율입니다. Keras의 0.99는 PyTorch 표기로 0.01에 해당합니다.
:::

## 7. 조기 종료와 모델 저장

Keras의 콜백에 해당하는 것이 PyTorch에는 따로 없습니다. 같은 동작을 반복문 안에 직접 씁니다.

:::pair EarlyStopping과 ModelCheckpoint
```keras
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint

es = EarlyStopping(monitor='val_loss', patience=5,
                   restore_best_weights=True)
mc = ModelCheckpoint('best_model.keras', monitor='val_loss',
                     save_best_only=True)

model_d.compile(optimizer='adam', loss='binary_crossentropy',
                metrics=['accuracy'])
history = model_d.fit(X_train, y_train, epochs=100, batch_size=32,
                      validation_split=0.2, callbacks=[es, mc],
                      verbose=0)

print("학습한 epoch 수:", len(history.history['loss']), "(최대 100)")
```
```pytorch
import copy

optimizer_d = torch.optim.Adam(model_d.parameters())
best_loss, best_state, wait, patience = float('inf'), None, 0, 5

for epoch in range(100):
    model_d.train()
    for xb, yb in loader:
        loss = loss_fn(model_d(xb), yb)
        optimizer_d.zero_grad()
        loss.backward()
        optimizer_d.step()

    model_d.eval()
    with torch.no_grad():
        val_loss = loss_fn(model_d(X_val), y_val).item()

    if val_loss < best_loss:                   # 좋아졌으면 기록하고 저장
        best_loss, wait = val_loss, 0
        best_state = copy.deepcopy(model_d.state_dict())
        torch.save(best_state, 'best_model.pt')      # ModelCheckpoint
    else:                                      # 아니면 기다린 횟수를 셉니다
        wait += 1
        if wait >= patience:                   # EarlyStopping
            break

model_d.load_state_dict(best_state)            # restore_best_weights=True
print("학습한 epoch 수:", epoch + 1, "(최대 100)")
```
- `wait`가 [Ch14](ch14.html) 14.4절에서 손으로 센 "개선 없이 지나간 epoch 수"입니다. `patience`에 도달하면 멈추고, 가장 좋았던 가중치로 되돌립니다.
- `state_dict()`는 모델의 모든 가중치와 편향을 담은 사전입니다. `copy.deepcopy`로 복사해 두지 않으면 학습이 진행되면서 값이 함께 바뀝니다.
:::

:::pair 저장한 모델 불러오기
```keras
from tensorflow.keras.models import load_model

model_d.save('final_model.keras')              # 구조와 가중치를 함께 저장
loaded = load_model('final_model.keras')

same = np.allclose(model_d.predict(X_test, verbose=0),
                   loaded.predict(X_test, verbose=0), atol=1e-6)
print("불러온 모델의 예측이 원래 모델과 같은가:", same)
```
```pytorch
torch.save(model_d.state_dict(), 'final_model.pt')   # 가중치만 저장

loaded = nn.Sequential(                        # 구조는 코드로 다시 만듭니다
    nn.Linear(20, 64), nn.ReLU(), nn.BatchNorm1d(64),
    nn.Dropout(0.3), nn.Linear(64, 1),
)
loaded.load_state_dict(torch.load('final_model.pt'))
loaded.eval()

with torch.no_grad():
    same = torch.allclose(model_d(X_test_t), loaded(X_test_t), atol=1e-6)
print("불러온 모델의 예측이 원래 모델과 같은가:", same)
```
- Keras의 `.keras` 파일에는 모델 구조와 가중치가 함께 들어 있습니다. PyTorch에서는 보통 가중치만 저장하고, 불러올 때 같은 구조의 모델을 코드로 먼저 만든 다음 가중치를 채웁니다.
:::

## 기본값이 다른 곳

같은 코드를 옮겼는데 결과가 조금 다르다면 아래 기본값의 차이일 수 있습니다.

| 항목 | Keras 기본값 | PyTorch 기본값 | 관련 절 |
|---|---|---|---|
| `Dense`·`Linear`의 가중치 초기화 | Glorot 균등분포 | $\pm 1/\sqrt{n_{\text{in}}}$ 범위의 균등분포 | [Ch13](ch13.html) 13.2절 |
| `Dense`·`Linear`의 편향 초기화 | 0 | $\pm 1/\sqrt{n_{\text{in}}}$ 범위의 균등분포 | [Ch13](ch13.html) 13.2절 |
| Adam 학습률 | 0.001 | 0.001 | [Ch13](ch13.html) 13.5절 |
| Adam의 $\epsilon$ | $10^{-7}$ | $10^{-8}$ | [Ch13](ch13.html) 13.5절 |
| 배치 정규화의 $\epsilon$ | 0.001 | $10^{-5}$ | [Ch14](ch14.html) 14.3절 |
| 배치 정규화 이동평균에서 새 값의 비중 | 0.01 (`momentum=0.99`) | 0.1 (`momentum=0.1`) | [Ch14](ch14.html) 14.3절 |
| 미니배치 섞기 | `fit`이 기본으로 섞는다 | `DataLoader(shuffle=True)`를 적어야 섞는다 | [Ch06](ch06.html) 6.5절 |
| 예측 모드 전환 | `predict`·`evaluate`가 자동으로 | `model.eval()`을 직접 부른다 | [Ch14](ch14.html) 14.2절 |

## 옮길 때 자주 하는 실수

- **출력층에 시그모이드나 소프트맥스를 넣고 `BCEWithLogitsLoss`·`CrossEntropyLoss`를 쓴다.** 활성화가 두 번 적용되어 오류 없이 학습이 느려지거나 성능이 낮게 나옵니다. 이 손실 함수들은 로짓을 받습니다.
- **`optimizer.zero_grad()`를 빠뜨린다.** 기울기가 step마다 누적되어 갱신이 점점 커집니다.
- **`model.eval()`을 부르지 않고 평가한다.** 드롭아웃과 배치 정규화가 학습 모드로 동작합니다.
- **정답의 자료형과 모양이 손실 함수와 맞지 않는다.** 이진분류와 회귀는 `float32`에 `(N, 1)`, 다중분류는 `long`에 `(N,)`입니다.
- **numpy 배열을 그대로 모델에 넣는다.** `torch.tensor(..., dtype=torch.float32)`로 바꿔야 합니다. numpy의 기본 실수형은 `float64`라서 자료형을 적지 않으면 가중치(`float32`)와 맞지 않아 오류가 납니다.

## 시험 준비와의 관계

시험에서는 Keras만 씁니다. PyTorch 코드를 외울 필요는 없고, 시험 전에는 dl4aice의 Keras 패턴에 집중하는 것이 맞습니다. 다만 PyTorch의 학습 반복문을 한 번 읽어 보면 `fit` 한 줄 안에서 어떤 일이 어떤 순서로 일어나는지가 분명해집니다. 이 교재의 [Ch06](ch06.html), [Ch12](ch12.html), [Ch13](ch13.html)에서 손으로 계산한 것이 그 순서입니다.
