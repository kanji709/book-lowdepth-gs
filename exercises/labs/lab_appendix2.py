"""附录二上机练习（习题 A2.1、A2.2 及附录二.3、二.4 算例）：A 矩阵与动物模型 MME。
运行：python3 exercises/labs/lab_appendix2.py"""
import numpy as np


def amat(ped):
    """表格法计算加性关系矩阵。ped[i] = (父, 母)，个体编号从 1 起，0 表示未知。"""
    n = len(ped); A = np.zeros((n, n))
    for i, (s, d) in enumerate(ped):
        for j in range(i):
            A[i, j] = A[j, i] = 0.5 * ((A[j, s - 1] if s else 0) + (A[j, d - 1] if d else 0))
        A[i, i] = 1 + (0.5 * A[s - 1, d - 1] if s and d else 0)
    return A


def mme(K, y, h2):
    """y = 1μ + Zu + e，Var(u) = Kσ²_A。y 为 {个体编号: 表型}。返回 μ̂、û、可靠性。"""
    n = K.shape[0]; ids = sorted(y); yv = np.array([y[i] for i in ids])
    X = np.ones((len(ids), 1)); Z = np.zeros((len(ids), n))
    for r, i in enumerate(ids):
        Z[r, i - 1] = 1
    lam = (1 - h2) / h2
    C = np.block([[X.T @ X, X.T @ Z], [Z.T @ X, Z.T @ Z + lam * np.linalg.inv(K)]])
    sol = np.linalg.solve(C, np.concatenate([X.T @ yv, Z.T @ yv]))
    rel = 1 - np.diag(np.linalg.inv(C))[1:] * lam / np.diag(K)
    return sol[0], sol[1:], rel


np.set_printoptions(precision=4, suppress=True)
print('附录二.3 算例（个体 4 为父女交配后代）：\n', amat([(0, 0), (0, 0), (1, 2), (1, 3)]))
mu, u, rel = mme(amat([(0, 0), (0, 0), (1, 2), (1, 3)]), {2: 2.8, 3: 4.1, 4: 4.6}, 0.3)
print(f'附录二.4 算例：μ̂ = {mu:.3f}，û = {u}，可靠性 = {rel}')
print('A2.1（个体 4 为母子交配后代）：\n', amat([(0, 0), (0, 0), (1, 2), (3, 2)]))
mu, u, rel = mme(amat([(0, 0), (0, 0), (1, 2)]), {1: 5.0, 2: 3.0, 3: 4.6}, 0.5)
print(f'A2.2：μ̂ = {mu:.3f}，û = {u}，可靠性 = {rel}')
