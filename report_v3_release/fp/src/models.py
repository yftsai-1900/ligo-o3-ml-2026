"""The autoencoders used in the project.  Input and output: (batch, 200 time steps, 2 detectors [H1, L1]).

    OfficialTransformerAE  method B0        challenge notebook (HDR_Challenge_LIGO.ipynb), ported to PyTorch
    OfficialPatchAE        method B0-patch  the same model, one token = one patch (20 steps x 2 det.) -> Dense(32)
    PatchTransformerAE     method B0'  ours: one patch of 10 samples x 2 detectors = one token
    DenseAE, LSTMAE        method A    GWAK paper (github.com/ML4GW/gwak)
"""
import torch
import torch.nn as nn
import torch.nn.functional as F


# --------------------------------------------------------------------------- official baseline (method B0)
class KerasLikeMHA(nn.Module):
    """keras.layers.MultiHeadAttention(key_dim=head_size, num_heads); output projected back to d_in."""

    def __init__(self, d_in, head_size, num_heads, dropout):
        super().__init__()
        self.h, self.k = num_heads, head_size
        self.q = nn.Linear(d_in, num_heads * head_size)
        self.kp = nn.Linear(d_in, num_heads * head_size)
        self.v = nn.Linear(d_in, num_heads * head_size)
        self.o = nn.Linear(num_heads * head_size, d_in)
        self.drop = dropout

    def forward(self, x):
        B, T, _ = x.shape
        q, k, v = (f(x).view(B, T, self.h, self.k).transpose(1, 2) for f in (self.q, self.kp, self.v))
        y = F.scaled_dot_product_attention(q, k, v, dropout_p=self.drop if self.training else 0.0)
        return self.o(y.transpose(1, 2).reshape(B, T, self.h * self.k))


class TransformerBlock(nn.Module):
    def __init__(self, d, head_size, num_heads, ff_dim, dropout):
        super().__init__()
        self.mha = KerasLikeMHA(d, head_size, num_heads, dropout)
        self.ln1, self.ln2 = nn.LayerNorm(d, eps=1e-6), nn.LayerNorm(d, eps=1e-6)
        self.ff1, self.ff2 = nn.Linear(d, ff_dim), nn.Linear(ff_dim, d)  # Conv1D(kernel_size=1) == Linear
        self.drop = nn.Dropout(dropout)

    def forward(self, inputs):
        x = self.ln1(self.drop(self.mha(inputs)))
        res = x + inputs
        x = self.drop(F.relu(self.ff1(res)))
        x = self.ln2(self.ff2(x))
        return x + res


class DenseDecoderBlock(nn.Module):
    def __init__(self, T, d, ff_dim, dropout):
        super().__init__()
        self.T, self.d = T, d
        self.l1, self.res = nn.Linear(T * d, ff_dim), nn.Linear(ff_dim, ff_dim)
        self.l2, self.l3 = nn.Linear(ff_dim, ff_dim), nn.Linear(ff_dim, ff_dim)
        self.out = nn.Linear(ff_dim, T * d)
        self.ln1, self.ln2 = nn.LayerNorm(ff_dim, eps=1e-6), nn.LayerNorm(ff_dim, eps=1e-6)
        self.ln3 = nn.LayerNorm(T * d, eps=1e-6)
        self.drop = nn.Dropout(dropout)

    def forward(self, inputs):
        x = inputs.flatten(1)
        x = self.ln1(self.drop(F.relu(self.l1(x))))
        res = self.res(x)
        x = self.ln2(self.drop(F.relu(self.l2(x)))) + res
        x = self.drop(F.relu(self.l3(x)))
        x = self.ln3(self.out(x)).view(-1, self.T, self.d)
        # As in the official notebook: `x + inputs`.  Together with the residual connections of the
        # transformer blocks this is an identity path around the 64-wide bottleneck (see the report).
        return x + inputs


class OfficialTransformerAE(nn.Module):
    """Model of HDR_Challenge_LIGO.ipynb (Codabench 2626): head_size=64, num_heads=2, ff_dim=64,
    2 transformer blocks, 1 dense block, dropout 0.1 (68,686 parameters)."""

    def __init__(self, T=200, d=2, head_size=64, num_heads=2, ff_dim=64, n_tf=2, n_dense=1, dropout=0.1):
        super().__init__()
        self.blocks = nn.Sequential(*[TransformerBlock(d, head_size, num_heads, ff_dim, dropout)
                                      for _ in range(n_tf)])
        self.dec = nn.Sequential(*[DenseDecoderBlock(T, d, ff_dim, dropout) for _ in range(n_dense)])
        self.out = nn.Linear(d, d)

    def forward(self, x):
        return self.out(self.dec(self.blocks(x)))


class OfficialPatchAE(nn.Module):
    """Method B0-patch: the official model (HDR_Challenge_LIGO.ipynb) with every layer and setting unchanged,
    except the token: the window is cut into patches of `patch` time steps x 2 detectors, and each patch is
    mapped to a d_model-dim token by Dense(patch*2 -> d_model).  The output Dense maps d_model -> patch*2.
    No positional encoding, as in the official model.  Default patch 20, d_model 32: 10 tokens (99,592
    parameters).

    The official decoder keeps its final `x + inputs`, but `inputs` are now the d_model-dim tokens, so this
    shortcut is a d_model-wide linear path embed -> out instead of an identity on the raw input: each patch
    is reconstructed through at most d_model directions (~ per-patch PCA).  With patch 20, d_model 32
    (40 -> 32 numbers) almost nothing is lost, so the model is still close to the identity."""

    def __init__(self, T=200, d=2, patch=20, d_model=32, head_size=64, num_heads=2, ff_dim=64, n_tf=2,
                 n_dense=1, dropout=0.1):
        super().__init__()
        assert T % patch == 0
        self.T, self.d, self.n = T, d, T // patch
        self.embed = nn.Linear(patch * d, d_model)
        self.blocks = nn.Sequential(*[TransformerBlock(d_model, head_size, num_heads, ff_dim, dropout)
                                      for _ in range(n_tf)])
        self.dec = nn.Sequential(*[DenseDecoderBlock(self.n, d_model, ff_dim, dropout) for _ in range(n_dense)])
        self.out = nn.Linear(d_model, patch * d)

    def forward(self, x):                             # (B, 200, 2)
        tok = x.reshape(x.shape[0], self.n, -1)       # (B, n, patch*2): token i = steps i*patch..(i+1)*patch-1
        y = self.out(self.dec(self.blocks(self.embed(tok))))
        return y.reshape(x.shape[0], self.T, self.d)


# --------------------------------------------------------------------------- GWAK paper (method A)
class DenseAE(nn.Module):
    """GWAK dense autoencoder (same layers as `LargeLinear` in github.com/ML4GW/gwak)."""

    def __init__(self, T=200, d=2, bottleneck=8):
        super().__init__()
        self.T, self.d = T, d
        self.enc = nn.Sequential(nn.Flatten(1), nn.Linear(T * d, 128), nn.ReLU(), nn.Linear(128, 512), nn.ReLU(),
                                 nn.Linear(512, bottleneck), nn.ReLU())
        self.dec = nn.Sequential(nn.Linear(bottleneck, 512), nn.ReLU(), nn.Linear(512, 128), nn.Tanh(),
                                 nn.Linear(128, T * d))

    def forward(self, x):
        return self.dec(self.enc(x)).view(-1, self.T, self.d)


class GwakLSTMEncoder(nn.Module):
    """Copied from github.com/ML4GW/gwak  gwak/train/train/nets.py::Encoder (GWAK 1 LSTM encoder)."""

    def __init__(self, seq_len, n_features, embedding_dim=64):
        super().__init__()
        self.seq_len, self.n_features, self.embedding_dim = seq_len, n_features, embedding_dim
        self.rnn1_0 = nn.LSTM(input_size=1, hidden_size=4, num_layers=2, batch_first=True)
        self.rnn1_1 = nn.LSTM(input_size=1, hidden_size=4, num_layers=2, batch_first=True)
        s = 20
        self.linear1 = nn.Linear(2 ** 8, s * 4)
        self.linear2 = nn.Linear(s * 4, s * 2)
        self.linear_passthrough = nn.Linear(2 * seq_len, s * 2)
        self.linear3 = nn.Linear(s * 4, embedding_dim)
        self.linearH = nn.Linear(4 * seq_len, 2 ** 7)
        self.linearL = nn.Linear(4 * seq_len, 2 ** 7)

    def forward(self, x):
        B = x.shape[0]
        other = self.linear_passthrough(x.reshape(B, 2 * self.seq_len))
        Hx, _ = self.rnn1_0(x[:, :, 0:1])
        Lx, _ = self.rnn1_1(x[:, :, 1:2])
        Hx = torch.tanh(self.linearH(Hx.reshape(B, 4 * self.seq_len)))
        Lx = torch.tanh(self.linearL(Lx.reshape(B, 4 * self.seq_len)))
        x = torch.tanh(self.linear1(torch.cat([Hx, Lx], dim=1)))
        x = torch.tanh(self.linear2(x))
        return torch.tanh(self.linear3(torch.cat([x, other], dim=1)))


class GwakLSTMDecoder(nn.Module):
    """Copied from github.com/ML4GW/gwak  nets.py::Decoder (its LSTM layers are declared but unused
    in forward, so they are omitted here)."""

    def __init__(self, seq_len, input_dim=64):
        super().__init__()
        self.seq_len = seq_len
        self.linearH = nn.Linear(2 * seq_len, seq_len)
        self.linearL = nn.Linear(2 * seq_len, seq_len)
        self.linear1 = nn.Linear(input_dim, 2 ** 8)
        self.linear2 = nn.Linear(2 ** 8, 2 * seq_len)

    def forward(self, x):
        x = torch.tanh(self.linear2(torch.tanh(self.linear1(x))))
        return torch.stack([self.linearH(x), self.linearL(x)], dim=2)


class LSTMAE(nn.Module):
    def __init__(self, T=200, d=2, bottleneck=8):
        super().__init__()
        self.enc = GwakLSTMEncoder(T, d, bottleneck)
        self.dec = GwakLSTMDecoder(T, bottleneck)

    def forward(self, x):
        return self.dec(self.enc(x))


# --------------------------------------------------------------------------- ours (method B0')
class PatchTransformerAE(nn.Module):
    """"A patch as a token" autoencoder.

    The 200 x 2 window is cut into 200/patch patches; one token = `patch` samples of both detectors
    (so H1 and L1 at the same time sit in the same token).  Tokens -> transformer encoder ->
    a `bottleneck`-dimensional latent vector (same size as the GWAK autoencoders) ->
    transformer decoder -> patches.  There is no skip path around the bottleneck.
    """

    def __init__(self, T=200, d=2, patch=10, d_model=64, nhead=4, ff=128, n_layers=2, bottleneck=8,
                 dropout=0.1):
        super().__init__()
        assert T % patch == 0
        self.T, self.d, self.p, self.n = T, d, patch, T // patch
        self.embed = nn.Linear(patch * d, d_model)
        self.pos_enc = nn.Parameter(torch.randn(1, self.n, d_model) * 0.02)
        self.pos_dec = nn.Parameter(torch.randn(1, self.n, d_model) * 0.02)

        def stack():
            layer = nn.TransformerEncoderLayer(d_model, nhead, ff, dropout, batch_first=True, norm_first=True)
            return nn.TransformerEncoder(layer, n_layers, enable_nested_tensor=False)

        self.encoder, self.decoder = stack(), stack()
        self.to_latent = nn.Linear(self.n * d_model, bottleneck)
        self.from_latent = nn.Linear(bottleneck, self.n * d_model)
        self.norm = nn.LayerNorm(d_model)
        self.head = nn.Linear(d_model, patch * d)

    def forward(self, x):
        B = x.shape[0]
        tok = self.embed(x.reshape(B, self.n, self.p * self.d))
        tok = tok + self.pos_enc
        z = torch.tanh(self.to_latent(self.encoder(tok).flatten(1)))
        h = self.from_latent(z).view(B, self.n, -1)
        h = h + self.pos_dec
        out = self.head(self.norm(self.decoder(h)))
        return out.reshape(B, self.T, self.d)


def n_params(m):
    return sum(p.numel() for p in m.parameters() if p.requires_grad)
