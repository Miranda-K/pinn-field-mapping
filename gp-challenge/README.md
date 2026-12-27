# Challenge: build a Gaussian process from scratch

You'll write `src/pinnfield/gp.py` yourself, one small function at a time. By the end you'll have the baseline your PINN has to beat, and you'll be able to explain every line.

**The loop for each step**

1. Read the idea, then write the function in `src/pinnfield/gp.py`. Replace the `raise NotImplementedError` line.
2. Run `python gp-challenge/check.py 1` (use the step's number). It tells you what's off.
3. If you're stuck, open **Hint**. Open **Solution** only after a real try, then close it and retype it from memory.
4. Answer the **Explain it** question out loud. Those are the interview questions.

**Setup:** `pip install scipy matplotlib`, and add `scipy` and `matplotlib` to `requirements.txt`. Ask Claude Code to explain things if you like, but tell it not to write the code for you.

**Good stopping points:** after step 3 (you get a picture) and after step 6 (you get a working model).

---

## The big idea

You measured the field at a few points. What is it everywhere else?

A GP makes one assumption: **points close together have similar fields.** Each guess is a weighted mix of your readings, and nearby readings count more. Far from every reading, it admits that it doesn't know.

---

## Step 1: How similar are two points? `rbf_kernel`

The **kernel** turns distance into a similarity score between 0 and 1:

$$k(a, b) = \exp\left(-\frac{|a - b|^2}{2\ell^2}\right)$$

- Same point → 1. Far apart → 0.
- **Length scale** ℓ = how far you can move before the field looks different.

Given `a_m` with m points and `b_m` with n points, return an (m, n) table where row i, column j is the score for a[i] and b[j].

<details><summary>Hint 1</summary>

You already did this in `biot_savart.py`: `chunk[:, None, :] - midpoints[None, :, :]` gives every pair of differences at once, with shape (m, n, 3).

</details>
<details><summary>Hint 2</summary>

Square the differences and sum over the last axis to get |a − b|², with shape (m, n). Then use `np.exp`.

</details>
<details><summary>Solution</summary>

```python
def rbf_kernel(a_m: np.ndarray, b_m: np.ndarray, length_scale_m: float) -> np.ndarray:
    """Similarity of every point in a (m, d) to every point in b (n, d), shape (m, n)."""
    d = a_m[:, None, :] - b_m[None, :, :]
    return np.exp(-np.sum(d**2, axis=-1) / (2 * length_scale_m**2))
```

</details>

**Explain it:** what would the guess look like if ℓ were far too small? Far too big?

---

## Step 2: Make a guess. `gp_mean`

This is your linear algebra class again. In your polynomial activity you solved v = A⁻¹b. Here you solve for one weight per reading:

$$w = (K + \sigma^2 I)^{-1} y \qquad\qquad \text{guess} = K_\text{cross}\, w$$

- `K_train` (K) = how similar the readings are to each other.
- `K_cross` = how similar each new place is to each reading.
- `noise_var` (σ²) goes on the diagonal. It tells the GP not to trust each reading completely.

<details><summary>Hint 1</summary>

`np.eye(n)` is the identity matrix, and `len(y)` is n.

</details>
<details><summary>Hint 2</summary>

Don't compute an inverse. `np.linalg.solve(A, y)` gives A⁻¹y directly, and it's faster and more accurate.

</details>
<details><summary>Solution</summary>

```python
def gp_mean(
    K_train: np.ndarray, K_cross: np.ndarray, y: np.ndarray, noise_var: float
) -> np.ndarray:
    """Best guess at q new places from n readings y.

    K_train: (n, n) covariance between readings. K_cross: (q, n) new places vs. readings.
    """
    K_noisy = K_train + noise_var * np.eye(len(y))
    return K_cross @ np.linalg.solve(K_noisy, y)
```

</details>

**Explain it:** why does the guess go to 0 far from all the readings?

---

## Step 3: How sure are you? `gp_std`

This is what makes a GP special, and what active sampling needs. Start with full uncertainty, then subtract what the readings told you:

$$\text{variance} = \text{prior} - \text{diag}\left(K_\text{cross}\,(K + \sigma^2 I)^{-1} K_\text{cross}^T\right)$$

`prior_var` is the variance before you've measured anything. Return the standard deviation, one number per new place.

<details><summary>Hint 1</summary>

`np.linalg.solve(K_noisy, K_cross.T)` works on a whole matrix at once. The result has shape (n, q).

</details>
<details><summary>Hint 2</summary>

You only need the diagonal of `K_cross @ solved`. Row i of the first times column i of the second is `np.sum(K_cross * solved.T, axis=1)`.

</details>
<details><summary>Hint 3</summary>

Rounding can turn a variance of 0 into −1e-16, and its square root is `nan`. Use `np.maximum(variance, 0)` first.

</details>
<details><summary>Solution</summary>

```python
def gp_std(
    K_train: np.ndarray, K_cross: np.ndarray, prior_var: float, noise_var: float
) -> np.ndarray:
    """Std dev of the true value (sensor noise not included) at the q new places."""
    K_noisy = K_train + noise_var * np.eye(len(K_train))
    solved = np.linalg.solve(K_noisy, K_cross.T)
    explained = np.sum(K_cross * solved.T, axis=1)  # diagonal of K_cross @ solved
    return np.sqrt(np.maximum(prior_var - explained, 0.0))
```

</details>

**See it:** run `python gp-challenge/show.py line`. The band should pinch at the readings and open up between and beyond them.

**Explain it:** the readings `y` aren't in this formula. What does that mean for choosing where to measure next?

---

## Step 4: Score the settings. `negative_log_likelihood`

Who picks ℓ and the noise? The data does. This function scores how badly a set of settings explains your readings. Lower is better, like a loss:

$$\underbrace{\tfrac{1}{2} y^T K_n^{-1} y}_{\text{misfit}} + \underbrace{\tfrac{1}{2} \log\det K_n}_{\text{flexibility}} + \underbrace{\tfrac{n}{2} \log 2\pi}_{\text{constant}} \qquad K_n = K + \sigma^2 I$$

The first term punishes settings that don't fit the data. The second punishes settings so flexible that they could fit anything. Together they guard against overfitting without a separate validation set.

<details><summary>Hint 1</summary>

`y @ np.linalg.solve(K_noisy, y)` is yᵀK⁻¹y.

</details>
<details><summary>Hint 2</summary>

The determinant of a big matrix can be too small for a float, so its log blows up. `sign, logdet = np.linalg.slogdet(K_noisy)` gives the log directly.

</details>
<details><summary>Solution</summary>

```python
def negative_log_likelihood(K_train: np.ndarray, y: np.ndarray, noise_var: float) -> float:
    """How badly these settings explain the readings y (lower is better)."""
    n = len(y)
    K_noisy = K_train + noise_var * np.eye(n)
    misfit = 0.5 * y @ np.linalg.solve(K_noisy, y)
    flexibility = 0.5 * np.linalg.slogdet(K_noisy)[1]
    return misfit + flexibility + 0.5 * n * np.log(2 * np.pi)
```

</details>

**Explain it:** why can't you just pick the settings with the smallest misfit?

---

## Step 5: From one number to three. `plain_kernel`

So far each reading was one number, but your sensor gives Bx, By and Bz. Stack them into one long list, point by point:

`[Bx0, By0, Bz0, Bx1, By1, Bz1, ...]`

So K grows to (3m, 3n), and each pair of points gets a 3×3 block. The plain model says that the components have nothing to do with each other, so each block is `similarity × identity`.

<details><summary>Hint</summary>

`np.kron(A, B)` replaces every number in A with that number times B. Order matters.

</details>
<details><summary>Solution</summary>

```python
def plain_kernel(a_m: np.ndarray, b_m: np.ndarray, length_scale_m: float) -> np.ndarray:
    """Kernel for 3-component B with no physics, shape (3m, 3n).

    Order: Bx, By, Bz of point 0, then Bx, By, Bz of point 1, and so on.
    """
    return np.kron(rbf_kernel(a_m, b_m, length_scale_m), np.eye(3))
```

</details>

**Explain it:** what do the zeros in each 3×3 block mean physically? Are they true for a real magnetic field?

---

## Step 6: Put it together. `FieldGP`

The setup and the optimizer are already written. You fill in two places:

- **6a, `loss`:** build the kernel for the training points and return the score from step 4.
- **6b, `predict`:** use steps 2 and 3 to get the mean and std at new points.

The kernel gives scores up to 1, so multiply it by `signal_std**2` to set how big the field's variations are.

<details><summary>Hint 1 (6a)</summary>

Two lines. `K = signal_std**2 * self.kernel_fn(...)`, then return the score. Remember that variance = std².

</details>
<details><summary>Hint 2 (6b)</summary>

You need K between training points, and K_cross between the new points and the training points. The prior variance is `signal_std**2`.

</details>
<details><summary>Hint 3 (6b)</summary>

`gp_mean` returns one long list. `.reshape(-1, 3)` turns it back into rows of Bx, By, Bz. Then multiply both results by `self.scale_t` to get tesla.

</details>
<details><summary>Solution (6a)</summary>

```python
            K = signal_std**2 * self.kernel_fn(self.points_m, self.points_m, length_scale_m)
            return negative_log_likelihood(K, self.y, noise_std**2)
```

</details>
<details><summary>Solution (6b)</summary>

```python
        points_m = np.asarray(points_m, dtype=float).reshape(-1, 3)
        signal_var, noise_var = self.signal_std**2, self.noise_std**2
        K = signal_var * self.kernel_fn(self.points_m, self.points_m, self.length_scale_m)
        K_cross = signal_var * self.kernel_fn(points_m, self.points_m, self.length_scale_m)
        mean = gp_mean(K, K_cross, self.y, noise_var)
        std = gp_std(K, K_cross, signal_var, noise_var)
        return mean.reshape(-1, 3) * self.scale_t, std.reshape(-1, 3) * self.scale_t
```

</details>

**One difference from the plan:** `CLAUDE.md` says to use scikit-learn for the GP. It has no curl-free kernel, so you're writing your own, and both models share the same code. That also makes the comparison fairer.

**Explain it:** the check prints the length scale it learned. Does it make sense next to a 2 cm coil measured from 3.2 cm above?

---

## Step 7: Add the physics. `curl_free_kernel`

Away from the coil, B = −∇φ. So instead of assuming that B is smooth, assume that **φ** is smooth and work out what that says about B. A covariance of two slopes is the slope of the covariance in both points, so you differentiate the φ kernel twice:

$$\frac{\partial^2}{\partial a_i\, \partial b_j}\; \ell^2 \exp\left(-\frac{|d|^2}{2\ell^2}\right) = \left(\delta_{ij} - \frac{d_i d_j}{\ell^2}\right) \exp\left(-\frac{|d|^2}{2\ell^2}\right) \qquad d = a - b$$

(δᵢⱼ is the identity matrix. The two minus signs from B = −∇φ cancel.) Try this derivative on paper first. It's one chain rule and one product rule.

Compared with step 5, each block is now `(I − d dᵀ/ℓ²) × similarity`. The off-diagonal numbers aren't zero anymore, so **measuring Bx now teaches the model about Bz.**

<details><summary>Hint 1</summary>

Get `d` like in step 1, with shape (m, n, 3). Every d dᵀ block at once is `d[..., :, None] * d[..., None, :]`, with shape (m, n, 3, 3).

</details>
<details><summary>Hint 2</summary>

To multiply (m, n) scores into (m, n, 3, 3) blocks, add two empty axes: `similarity[..., None, None]`.

</details>
<details><summary>Hint 3</summary>

You need the axes in the order (point a, component, point b, component) before flattening: `.transpose(0, 2, 1, 3).reshape(3 * m, 3 * n)`.

</details>
<details><summary>Solution</summary>

```python
def curl_free_kernel(a_m: np.ndarray, b_m: np.ndarray, length_scale_m: float) -> np.ndarray:
    """Kernel for B = -grad(phi), same shape and order as plain_kernel."""
    d = a_m[:, None, :] - b_m[None, :, :]
    d_dT = d[..., :, None] * d[..., None, :]
    similarity = rbf_kernel(a_m, b_m, length_scale_m)[..., None, None]
    blocks = (np.eye(3) - d_dT / length_scale_m**2) * similarity
    return blocks.transpose(0, 2, 1, 3).reshape(3 * len(a_m), 3 * len(b_m))
```

</details>

**Explain it:** this enforces zero curl but not zero divergence. Which part of your PINN handles the divergence?

---

## The payoff

Run `python gp-challenge/show.py compare` (it takes a minute or two). It fits both models to 10, 20, 40 and 80 simulated readings, 10 times each, and plots the error. These are your own numbers, from your own code.

The 0.5 mm position error in `show.py` is a guess, so change `POSITION_SIGMA_M` once you've picked a realistic one.

Before you move on, answer these:

1. How much does the physics help, and does that change with the number of readings? Compare the gap with the spread between seeds.
2. Your PINN also knows ∇·B = 0. Should it beat the curl-free GP? What would you say if it doesn't?
3. The GP assumes the same noise everywhere. Where on your grid is that most wrong?

Next: turn the checks you understand best into `tests/test_gp.py`, commit, and start the plain neural network.
