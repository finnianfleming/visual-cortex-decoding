import numpy as np
from sklearn.linear_model import Ridge

from .metrics import angles, mae, targets


def fit_ridge(train_x, train_y, val_x, val_y, alphas, period=180):
    scores = []
    best_score = np.inf
    for alpha in alphas:
        model = Ridge(alpha=alpha, solver="cholesky").fit(train_x, targets(train_y, period))
        score = mae(angles(model.predict(val_x), period=period), val_y, period)
        scores.append((alpha, score))
        if score < best_score:
            best_model, best_alpha, best_score = model, alpha, score
    return best_model.predict, best_alpha, scores


def fit_network(train_x, train_y, val_x, val_y, config, period=180):
    import copy
    import torch
    from torch import nn

    torch.manual_seed(config["network_seed"])
    network = nn.Sequential(nn.Linear(train_x.shape[1], config["hidden"]), nn.ReLU(),
                            nn.Linear(config["hidden"], 2))
    optimizer = torch.optim.AdamW(network.parameters(), lr=config["learning_rate"],
                                  weight_decay=config["weight_decay"])
    x = torch.from_numpy(train_x)
    y = torch.from_numpy(targets(train_y, period).astype(np.float32))
    checkpoints = config["epochs"]
    scores = []
    best_score = np.inf

    @torch.inference_mode()
    def predict(array):
        return network(torch.from_numpy(array)).numpy()

    for epoch in range(1, max(checkpoints) + 1):
        for batch in torch.randperm(len(y)).split(config["batch_size"]):
            optimizer.zero_grad()
            loss = nn.functional.mse_loss(network(x[batch]), y[batch])
            loss.backward()
            optimizer.step()
        if epoch in checkpoints:
            score = mae(angles(predict(val_x), period=period), val_y, period)
            scores.append((epoch, score))
            if score < best_score:
                best_epoch, best_score = epoch, score
                best_state = copy.deepcopy(network.state_dict())
    network.load_state_dict(best_state)
    network.eval()
    return predict, best_epoch, scores
