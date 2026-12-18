# Hands-On AI Final Project: GW Anomaly Detection
# Title: Can we use ML to train a detector that beats matched filters?

## Physics Question

### How to get data?

1. matched filter requires precise information of waveform
2. GW signals apart from BBH will need simulation, but this might contain a lot of different waveform.
3. identify these waveforms can increase information for researchers both from of aspect of the amount of data and properties.
4. ML training for **anomaly detection** is worth exploring!

5. some background information of LIGO detection

### The paper you start from: Codabench code
1. cite Raikman's figures, Colab figures
!!!!!!!!!!!!
2. our claim: patch-transformer

## Data, Baseline, Method

### Data Card & Baseline
per window physics meaning,
!!!!!!!!!!!!
metric: ROC, AUC. They are COMMON metric for anomaly detection
baseline: Colab ROC and AUC...? 
    Colab 參數量最小＋跑最快 --> 再確認

### Method
GWAK patch-transformer AE
Colab patch-transformer AE
(Isolation Forest)


### Transformer Setting

1. generate a workflow diagram
2. generate a comparison table

#### one window: 200x2 data point

#### patch_size: # of datapoints per token
    wen:sweep, jerry: fixed

#### laten_space_dimension
    wen:???, jerry: 8,

#### convolution
    wen: linear, jerry linear

%% MHA: multi-head attention https://andy6804tw.github.io/2021/05/03/ntu-multi-head-self-attention/
    wen: encoder才有MHA和FFN, jerry: encoder和decoder都有MHA,FFN --> 更正，都有


convolution & MHA的差別...?

#### FFN?

## Isolation Forest
no time/position label, so size should a a critical factor...?

## Results, Summary
limitation: 高頻, 脈衝星
next step: 理論 ??? 
