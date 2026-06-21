                                       node2vec: Scalable Feature Learning for Networks

                                              Aditya Grover                                                                               Jure Leskovec

                                              Stanford University                                                                         Stanford University

                                       adityag@cs.stanford.edu                                                                        jure@cs.stanford.edu

arXiv:1607.00653v1 [cs.SI] 3 Jul 2016  ABSTRACT                                                                                       predict whether a pair of nodes in a network should have an edge
                                                                                                                                      connecting them [18]. Link prediction is useful in a wide variety
                                       Prediction tasks over nodes and edges in networks require careful                              of domains; for instance, in genomics, it helps us discover novel
                                       effort in engineering features used by learning algorithms. Recent                             interactions between genes, and in social networks, it can identify
                                       research in the broader field of representation learning has led to                            real-world friends [2, 34].
                                       significant progress in automating prediction by learning the fea-
                                       tures themselves. However, present feature learning approaches                                    Any supervised machine learning algorithm requires a set of in-
                                       are not expressive enough to capture the diversity of connectivity                             formative, discriminating, and independent features. In prediction
                                       patterns observed in networks.                                                                 problems on networks this means that one has to construct a feature
                                                                                                                                      vector representation for the nodes and edges. A typical solution in-
                                          Here we propose node2vec, an algorithmic framework for learn-                               volves hand-engineering domain-specific features based on expert
                                       ing continuous feature representations for nodes in networks. In                               knowledge. Even if one discounts the tedious effort required for
                                       node2vec, we learn a mapping of nodes to a low-dimensional space                               feature engineering, such features are usually designed for specific
                                       of features that maximizes the likelihood of preserving network                                tasks and do not generalize across different prediction tasks.
                                       neighborhoods of nodes. We define a flexible notion of a node's
                                       network neighborhood and design a biased random walk procedure,                                   An alternative approach is to learn feature representations by
                                       which efficiently explores diverse neighborhoods. Our algorithm                                solving an optimization problem [4]. The challenge in feature learn-
                                       generalizes prior work which is based on rigid notions of network                              ing is defining an objective function, which involves a trade-off
                                       neighborhoods, and we argue that the added flexibility in exploring                            in balancing computational efficiency and predictive accuracy. On
                                       neighborhoods is the key to learning richer representations.                                   one side of the spectrum, one could directly aim to find a feature
                                                                                                                                      representation that optimizes performance of a downstream predic-
                                          We demonstrate the efficacy of node2vec over existing state-of-                             tion task. While this supervised procedure results in good accu-
                                       the-art techniques on multi-label classification and link prediction                           racy, it comes at the cost of high training time complexity due to a
                                       in several real-world networks from diverse domains. Taken to-                                 blowup in the number of parameters that need to be estimated. At
                                       gether, our work represents a new way for efficiently learning state-                          the other extreme, the objective function can be defined to be inde-
                                       of-the-art task-independent representations in complex networks.                               pendent of the downstream prediction task and the representations
                                                                                                                                      can be learned in a purely unsupervised way. This makes the op-
                                       Categories and Subject Descriptors: H.2.8 [Database Manage-                                    timization computationally efficient and with a carefully designed
                                       ment]: Database applications--Data mining; I.2.6 [Artificial In-                               objective, it results in task-independent features that closely match
                                       telligence]: Learning                                                                          task-specific approaches in predictive accuracy [21, 23].
                                       General Terms: Algorithms; Experimentation.
                                       Keywords: Information networks, Feature learning, Node embed-                                     However, current techniques fail to satisfactorily define and opti-
                                       dings, Graph representations.                                                                  mize a reasonable objective required for scalable unsupervised fea-
                                                                                                                                      ture learning in networks. Classic approaches based on linear and
                                       1. INTRODUCTION                                                                                non-linear dimensionality reduction techniques such as Principal
                                                                                                                                      Component Analysis, Multi-Dimensional Scaling and their exten-
                                          Many important tasks in network analysis involve predictions                                sions [3, 27, 30, 35] optimize an objective that transforms a repre-
                                       over nodes and edges. In a typical node classification task, we                                sentative data matrix of the network such that it maximizes the vari-
                                       are interested in predicting the most probable labels of nodes in                              ance of the data representation. Consequently, these approaches in-
                                       a network [33]. For example, in a social network, we might be                                  variably involve eigendecomposition of the appropriate data matrix
                                       interested in predicting interests of users, or in a protein-protein in-                       which is expensive for large real-world networks. Moreover, the
                                       teraction network we might be interested in predicting functional                              resulting latent representations give poor performance on various
                                       labels of proteins [25, 37]. Similarly, in link prediction, we wish to                         prediction tasks over networks.

                                       Permission to make digital or hard copies of all or part of this work for personal or             Alternatively, we can design an objective that seeks to preserve
                                       classroom use is granted without fee provided that copies are not made or distributed          local neighborhoods of nodes. The objective can be efficiently op-
                                       for profit or commercial advantage and that copies bear this notice and the full citation      timized using stochastic gradient descent (SGD) akin to backpro-
                                       on the first page. Copyrights for components of this work owned by others than the             pogation on just single hidden-layer feedforward neural networks.
                                       author(s) must be honored. Abstracting with credit is permitted. To copy otherwise, or         Recent attempts in this direction [24, 28] propose efficient algo-
                                       republish, to post on servers or to redistribute to lists, requires prior specific permission  rithms but rely on a rigid notion of a network neighborhood, which
                                       and/or a fee. Request permissions from permissions@acm.org.                                    results in these approaches being largely insensitive to connectiv-
                                                                                                                                      ity patterns unique to networks. Specifically, nodes in networks
                                       KDD '16, August 13 - 17, 2016, San Francisco, CA, USA

                                        c 2016 Copyright held by the owner/author(s). Publication rights licensed to ACM.
                                       ISBN 978-1-4503-4232-2/16/08. . . $15.00

                                       DOI: http://dx.doi.org/10.1145/2939672.2939754

---
could be organized based on communities they belong to (i.e., ho-       s1     s2  s7      s8
mophily); in other cases, the organization could be based on the
structural roles of nodes in the network (i.e., structural equiva-          u          s6      BFS
lence) [7, 10, 36]. For instance, in Figure 1, we observe nodes                                DFS
u and s1 belonging to the same tightly knit community of nodes,                            s9
while the nodes u and s6 in the two distinct communities share the      s3     s4  s5
same structural role of a hub node. Real-world networks commonly
exhibit a mixture of such equivalences. Thus, it is essential to allow  Figure 1: BFS and DFS search strategies from node u (k = 3).
for a flexible algorithm that can learn node representations obeying
both principles: ability to learn representations that embed nodes             principles in network science, providing flexibility in discov-
from the same network community closely together, as well as to                ering representations conforming to different equivalences.
learn representations where nodes that share similar roles have sim-       3. We extend node2vec and other feature learning methods based
ilar embeddings. This would allow feature learning algorithms to               on neighborhood preserving objectives, from nodes to pairs
generalize across a wide variety of domains and prediction tasks.              of nodes for edge-based prediction tasks.
                                                                           4. We empirically evaluate node2vec for multi-label classifica-
Present work. We propose node2vec, a semi-supervised algorithm                 tion and link prediction on several real-world datasets.
for scalable feature learning in networks. We optimize a custom            The rest of the paper is structured as follows. In Section 2, we
graph-based objective function using SGD motivated by prior work        briefly survey related work in feature learning for networks. We
on natural language processing [21]. Intuitively, our approach re-      present the technical details for feature learning using node2vec
turns feature representations that maximize the likelihood of pre-      in Section 3. In Section 4, we empirically evaluate node2vec on
serving network neighborhoods of nodes in a d-dimensional fea-          prediction tasks over nodes and edges on various real-world net-
ture space. We use a 2nd order random walk approach to generate         works and assess the parameter sensitivity, perturbation analysis,
(sample) network neighborhoods for nodes.                               and scalability aspects of our algorithm. We conclude with a dis-
                                                                        cussion of the node2vec framework and highlight some promis-
   Our key contribution is in defining a flexible notion of a node's    ing directions for future work in Section 5. Datasets and a refer-
network neighborhood. By choosing an appropriate notion of a            ence implementation of node2vec are available on the project page:
neighborhood, node2vec can learn representations that organize          http://snap.stanford.edu/node2vec.
nodes based on their network roles and/or communities they be-
long to. We achieve this by developing a family of biased random        2. RELATED WORK
walks, which efficiently explore diverse neighborhoods of a given
node. The resulting algorithm is flexible, giving us control over the      Feature engineering has been extensively studied by the machine
search space through tunable parameters, in contrast to rigid search    learning community under various headings. In networks, the con-
procedures in prior work [24, 28]. Consequently, our method gen-        ventional paradigm for generating features for nodes is based on
eralizes prior work and can model the full spectrum of equivalences     feature extraction techniques which typically involve some seed
observed in networks. The parameters governing our search strat-        hand-crafted features based on network properties [8, 11]. In con-
egy have an intuitive interpretation and bias the walk towards dif-     trast, our goal is to automate the whole process by casting feature
ferent network exploration strategies. These parameters can also        extraction as a representation learning problem in which case we
be learned directly using a tiny fraction of labeled data in a semi-    do not require any hand-engineered features.
supervised fashion.
                                                                           Unsupervised feature learning approaches typically exploit the
   We also show how feature representations of individual nodes         spectral properties of various matrix representations of graphs, es-
can be extended to pairs of nodes (i.e., edges). In order to generate   pecially the Laplacian and the adjacency matrices. Under this linear
feature representations of edges, we compose the learned feature        algebra perspective, these methods can be viewed as dimensional-
representations of the individual nodes using simple binary oper-       ity reduction techniques. Several linear (e.g., PCA) and non-linear
ators. This compositionality lends node2vec to prediction tasks         (e.g., IsoMap) dimensionality reduction techniques have been pro-
involving nodes as well as edges.                                       posed [3, 27, 30, 35]. These methods suffer from both computa-
                                                                        tional and statistical performance drawbacks. In terms of computa-
   Our experiments focus on two common prediction tasks in net-         tional efficiency, eigendecomposition of a data matrix is expensive
works: a multi-label classification task, where every node is as-       unless the solution quality is significantly compromised with ap-
signed one or more class labels and a link prediction task, where we    proximations, and hence, these methods are hard to scale to large
predict the existence of an edge given a pair of nodes. We contrast     networks. Secondly, these methods optimize for objectives that are
the performance of node2vec with state-of-the-art feature learning      not robust to the diverse patterns observed in networks (such as ho-
algorithms [24, 28]. We experiment with several real-world net-         mophily and structural equivalence) and make assumptions about
works from diverse domains, such as social networks, information        the relationship between the underlying network structure and the
networks, as well as networks from systems biology. Experiments         prediction task. For instance, spectral clustering makes a strong
demonstrate that node2vec outperforms state-of-the-art methods by       homophily assumption that graph cuts will be useful for classifica-
up to 26.7% on multi-label classification and up to 12.6% on link       tion [29]. Such assumptions are reasonable in many scenarios, but
prediction. The algorithm shows competitive performance with            unsatisfactory in effectively generalizing across diverse networks.
even 10% labeled data and is also robust to perturbations in the
form of noisy or missing edges. Computationally, the major phases          Recent advancements in representational learning for natural lan-
of node2vec are trivially parallelizable, and it can scale to large     guage processing opened new ways for feature learning of discrete
networks with millions of nodes in a few hours.                         objects such as words. In particular, the Skip-gram model [21] aims
                                                                        to learn continuous feature representations for words by optimiz-
   Overall our paper makes the following contributions:                 ing a neighborhood preserving likelihood objective. The algorithm
   1. We propose node2vec, an efficient scalable algorithm for

       feature learning in networks that efficiently optimizes a novel
       network-aware, neighborhood preserving objective using SGD.
   2. We show how node2vec is in accordance with established

---
proceeds as follows: It scans over the words of a document, and          hood of every source-neighborhood node pair as a softmax
for every word it aims to embed it such that the word's features         unit parametrized by a dot product of their features:
can predict nearby words (i.e., words inside some context win-
dow). The word feature representations are learned by optmizing               P r(ni|f (u)) =  exp(f (ni) · f (u)) .
the likelihood objective using SGD with negative sampling [22].                                vV exp(f (v) · f (u))
The Skip-gram objective is based on the distributional hypothe-
sis which states that words in similar contexts tend to have similar     With the above assumptions, the objective in Eq. 1 simplifies to:
meanings [9]. That is, similar words tend to appear in similar word
neighborhoods.                                                           max      - log Zu +             f (ni) · f (u) . (2)
                                                                         f
   Inspired by the Skip-gram model, recent research established               uV               niNS (u)
an analogy for networks by representing a network as a "docu-
ment" [24, 28]. The same way as a document is an ordered se-             The per-node partition function, Zu = vV exp(f (u) · f (v)),
quence of words, one could sample sequences of nodes from the            is expensive to compute for large networks and we approximate it
underlying network and turn a network into a ordered sequence of         using negative sampling [22]. We optimize Eq. 2 using stochastic
nodes. However, there are many possible sampling strategies for          gradient ascent over the model parameters defining the features f .
nodes, resulting in different learned feature representations. In fact,
as we shall show, there is no clear winning sampling strategy that          Feature learning methods based on the Skip-gram architecture
works across all networks and all prediction tasks. This is a major      have been originally developed in the context of natural language [21].
shortcoming of prior work which fail to offer any flexibility in sam-    Given the linear nature of text, the notion of a neighborhood can be
pling of nodes from a network [24, 28]. Our algorithm node2vec           naturally defined using a sliding window over consecutive words.
overcomes this limitation by designing a flexible objective that is      Networks, however, are not linear, and thus a richer notion of a
not tied to a particular sampling strategy and provides parameters       neighborhood is needed. To resolve this issue, we propose a ran-
to tune the explored search space (see Section 3).                       domized procedure that samples many different neighborhoods of a
                                                                         given source node u. The neighborhoods NS(u) are not restricted
   Finally, for both node and edge based prediction tasks, there is      to just immediate neighbors but can have vastly different structures
a body of recent work for supervised feature learning based on ex-       depending on the sampling strategy S.
isting and novel graph-specific deep network architectures [15, 16,
17, 31, 39]. These architectures directly minimize the loss function     3.1 Classic search strategies
for a downstream prediction task using several layers of non-linear
transformations which results in high accuracy, but at the cost of          We view the problem of sampling neighborhoods of a source
scalability due to high training time requirements.                      node as a form of local search. Figure 1 shows a graph, where
                                                                         given a source node u we aim to generate (sample) its neighbor-
3. FEATURE LEARNING FRAMEWORK                                            hood NS(u). Importantly, to be able to fairly compare different
                                                                         sampling strategies S, we shall constrain the size of the neighbor-
   We formulate feature learning in networks as a maximum like-          hood set NS to k nodes and then sample multiple sets for a single
lihood optimization problem. Let G = (V, E) be a given net-              node u. Generally, there are two extreme sampling strategies for
work. Our analysis is general and applies to any (un)directed,           generating neighborhood set(s) NS of k nodes:
(un)weighted network. Let f : V  Rd be the mapping func-
tion from nodes to feature representaions we aim to learn for a              · Breadth-first Sampling (BFS) The neighborhood NS is re-
downstream prediction task. Here d is a parameter specifying the                stricted to nodes which are immediate neighbors of the source.
number of dimensions of our feature representation. Equivalently,               For example, in Figure 1 for a neighborhood of size k = 3,
f is a matrix of size |V | × d parameters. For every source node                BFS samples nodes s1, s2, s3.
u  V , we define NS(u)  V as a network neighborhood of node
u generated through a neighborhood sampling strategy S.                      · Depth-first Sampling (DFS) The neighborhood consists of
                                                                                nodes sequentially sampled at increasing distances from the
   We proceed by extending the Skip-gram architecture to networks               source node. In Figure 1, DFS samples s4, s5, s6.
[21, 24]. We seek to optimize the following objective function,
which maximizes the log-probability of observing a network neigh-           The breadth-first and depth-first sampling represent extreme sce-
borhood NS(u) for a node u conditioned on its feature representa-        narios in terms of the search space they explore leading to interest-
tion, given by f :                                                       ing implications on the learned representations.

max      log P r(NS(u)|f (u)).                (1)                           In particular, prediction tasks on nodes in networks often shut-
f                                                                        tle between two kinds of similarities: homophily and structural
     uV                                                                  equivalence [12]. Under the homophily hypothesis [7, 36] nodes
                                                                         that are highly interconnected and belong to similar network clus-
   In order to make the optimization problem tractable, we make          ters or communities should be embedded closely together (e.g.,
two standard assumptions:                                                nodes s1 and u in Figure 1 belong to the same network commu-
                                                                         nity). In contrast, under the structural equivalence hypothesis [10]
    · Conditional independence. We factorize the likelihood by as-       nodes that have similar structural roles in networks should be em-
       suming that the likelihood of observing a neighborhood node       bedded closely together (e.g., nodes u and s6 in Figure 1 act as
       is independent of observing any other neighborhood node           hubs of their corresponding communities). Importantly, unlike ho-
       given the feature representation of the source:                   mophily, structural equivalence does not emphasize connectivity;
                                                                         nodes could be far apart in the network and still have the same
P r(NS(u)|f (u)) =            P r(ni|f (u)).                             structural role. In real-world, these equivalence notions are not ex-
                                                                         clusive; networks commonly exhibit both behaviors where some
                    niNS (u)                                             nodes exhibit homophily while others reflect structural equivalence.

· Symmetry in feature space. A source node and neighbor-                    We observe that BFS and DFS strategies play a key role in pro-
   hood node have a symmetric effect over each other in fea-             ducing representations that reflect either of the above equivalences.
   ture space. Accordingly, we model the conditional likeli-             In particular, the neighborhoods sampled by BFS lead to embed-
                                                                         dings that correspond closely to structural equivalence. Intuitively,

---
we note that in order to ascertain structural equivalence, it is of-

ten sufficient to characterize the local neighborhoods accurately.                                                                                                                     x1                                                   x2

bnFeroiirdgeghxebasomrahnpodleo,hdsustbrousfccetaauncrahblneeoqiduneifv.earBrleeyndrcejeustsbrtaicsbteyidnogobsnseenxarerv1ctiwhnogtorkt=nhree1oalirembsymsnueocd=dhixa1eats2/es,q          =1                                            =1/q

BofFtSheacnheiiegvhebsotrhhiosocdhaorfaecvteerriyzantoiodne.aAndddoibtitoainnasllay,minicBroFvsSco, pniocdvesi=eiw1n/q                                                                         v                                           =1/q

the sampled neighborhoods tend to repeat manyt=im1e/sp. This is also                                                 x3                                                                  =1/p                                                   x3

important as it reduces the variance in chtaracterizing the distribu-                                                                                                               t

tion of 1-hop nodes with respect the source node. However, a very

small portion of the graph is explored for any given k.                                                                                                                             Figure 2: Illustration of the random walk procedure in node2vec.
                                                                                                                                                                                    The walk just transitioned from t to v and is now evaluating its next
The opposite is true for DFS which can explore larger parts of                                                                                                                      step out of node v. Edge labels indicate search biases .

the network as it can move further away from the source node u

(with sample size k being fixed). In DFS, the sampled nodes more

accurately reflect a macro-view of the neighborhood which is es-                                                                                                                    and dtx denotes the shortest path distance between nodes t and x.
                                                                                                                                                                                    Note that dtx must be one of {0, 1, 2}, and hence, the two parame-
sential in inferring communities based on homophily. However,                                                                                                                       ters are necessary and sufficient to guide the walk.

the issue with DFS is that it is important to not only infer which                                                                                                                     Intuitively, parameters p and q control how fast the walk explores

nteordizee-toth-enoedxeacdtenpaetnudreenocifetsheexseistdeinpeanndeetnwcoiersks.,1bTuhtisalissohtaordchgairvsaec2n-                                                                 BFS ands6leaves the neighborhood of starting node u. In particular, the

we have a constrain on the sample size and a large neighborhood                                                                                                                     parameters allow our search procedure to (approximately) interpo-

to explore, resulting in high variance. Secondly, movinug to much                                                                                                                   DFS late betwsee7n BFS and DFS and thereby reflect an affinity for dif-

greater depths leads to complex dependencies since a sampled node                                                                                                                   ferent notions of node equivalences.

may  be far from the source  and  potentially  less representative.  s4                                                                                                             Rmeetdsui5artnelpyarreavmisiettienrg,  p. Parameter   p controls the  likelihood of im-
                                                                                                                                                                                                                           a node in the  walk. Setting   it to a high value
3.2    node2vec                                 s3

   Building on the above observations, we design a flexible neigh-                                                                                                                  (> max(q, 1)) ensures that we are less likely to sample an already-
borhood sampling strategy which allows us to smoothly interpolate
between BFS and DFS. We achieve this by developing a flexible                                                                                                                       visited node in the following two steps (unless the next node in
biased random walk procedure that can explore neighborhoods in a
BFS as well as DFS fashion.                                                                                                                                                         the walk had no other neighbor). This strategy encourages moder-

                                                                                                                                                                                    ate exploration and avoids 2-hop redundancy in sampling. On the

                                                                                                                                                                                    other hand, if p is low (< min(q, 1)), it would lead the walk to

                                                                                                                                                                                    backtrack a step (Figure 2) and this would keep the walk "local"

3.2.1 Random Walks                                                                                                                                                                  close to the starting node u.

   Formally, given a source node u, we simulate a random walk of                                                                                                                    In-out parameter, q. Parameter q allows the search to differentiate
fixed length l. Let ci denote the ith node in the walk, starting with                                                                                                               between "inward" and "outward" nodes. Going back to Figure 2,
c0 = u. Nodes ci are generated by the following distribution:                                                                                                                       if q > 1, the random walk is biased towards nodes close to node t.
                                                                                                                                                                                    Such walks obtain a local view of the underlying graph with respect
     P (ci = x | ci-1 = v) =         vx        if (v, x)  E                                                                                                                         to the start node in the walk and approximate BFS behavior in the
                                       Z       otherwise                                                                                                                            sense that our samples comprise of nodes within a small locality.

                                     0                                                                                                                                                 In contrast, if q < 1, the walk is more inclined to visit nodes
                                                                                                                                                                                    which are further away from the node t. Such behavior is reflec-
where vx is the unnormalized transition probability between nodes                                                                                                                   tive of DFS which encourages outward exploration. However, an
v and x, and Z is the normalizing constant.                                                                                                                                         essential difference here is that we achieve DFS-like exploration
                                                                                                                                                                                    within the random walk framework. Hence, the sampled nodes are
3.2.2 Search bias                                                                                                                                                                   not at strictly increasing distances from a given source node u, but
                                                                                                                                                                                    in turn, we benefit from tractable preprocessing and superior sam-
   The simplest way to bias our random walks would be to sample                                                                                                                     pling efficiency of random walks. Note that by setting v,x to be
the next node based on the static edge weights wvx i.e., vx = wvx.                                                                                                                  a function of the preceeding node in the walk t, the random walks
(In case of unweighted graphs wvx = 1.) However, this does                                                                                                                          are 2nd order Markovian.
not allow us to account for the network structure and guide our
search procedure to explore different types of network neighbor-                                                                                                                    Benefits of random walks. There are several benefits of random
hoods. Additionally, unlike BFS and DFS which are extreme sam-                                                                                                                      walks over pure BFS/DFS approaches. Random walks are compu-
pling paradigms suited for structural equivalence and homophily                                                                                                                     tationally efficient in terms of both space and time requirements.
respectively, our random walks should accommodate for the fact                                                                                                                      The space complexity to store the immediate neighbors of every
that these notions of equivalence are not competing or exclusive,                                                                                                                   node in the graph is O(|E|). For 2nd order random walks, it is
and real-world networks commonly exhibit a mixture of both.                                                                                                                         helpful to store the interconnections between the neighbors of ev-
                                                                                                                                                                                    ery node, which incurs a space complexity of O(a2|V |) where a
   We define a 2nd order random walk with two parameters p and q                                                                                                                    is the average degree of the graph and is usually small for real-
which guide the walk: Consider a random walk that just traversed                                                                                                                    world networks. The other key advantage of random walks over
edge (t, v) and now resides at node v (Figure 2). The walk now                                                                                                                      classic search-based sampling strategies is its time complexity. In
needs to decide on the next step so it evaluates the transition prob-                                                                                                               particular, by imposing graph connectivity in the sample genera-
abilities vx on edges (v, x) leading from v. We set the unnormal-                                                                                                                   tion process, random walks provide a convenient mechanism to in-
ized transition probability to vx = pq(t, x) · wvx, where                                                                                                                           crease the effective sampling rate by reusing samples across differ-
                                                                                                                                                                                    ent source nodes. By simulating a random walk of length l > k we
                             1       if dtx = 0                                                                                                                                     can generate k samples for l - k nodes at once due to the Marko-
                                     if dtx = 1
                                  p  if dtx = 2
                             

     pq(t, x) = 1

                                  1
                             

                                  q

---
Operator         Symbol           Definition                            between nodes in the underlying network, we extend them to pairs
                                                                        of nodes using a bootstrapping approach over the feature represen-
Average             · 1¯  [f (u)  f (v)]i  =  fi (u)+fi (v)             tations of the individual nodes.
Hadamard            · 2¯                              2
Weighted-L1                                                                Given two nodes u and v, we define a binary operator  over the
Weighted-L2               [f (u) f (v)]i = fi(u)  fi(v)                 corresponding feature vectors f (u) and f (v) in order to generate
                                                                        a representation g(u, v) such that g : V × V  Rd where d is
                          f (u) · f (v) 1¯i = |fi(u) - fi(v)|           the representation size for the pair (u, v). We want our operators
                          f (u) · f (v) 2¯i = |fi(u) - fi(v)|2          to be generally defined for any pair of nodes, even if an edge does
                                                                        not exist between the pair since doing so makes the representations
Table 1: Choice of binary operators  for learning edge features.        useful for link prediction where our test set contains both true and
The definitions correspond to the ith component of g(u, v).             false edges (i.e., do not exist). We consider several choices for the
                                                                        operator  such that d = d which are summarized in Table 1.
vian nature of the random walk. Hence, our effective complexity
                                                                        4. EXPERIMENTS
is O      l      per sample. For example, in Figure 1 we sample a
      k(l-k)                                                               The objective in Eq. 2 is independent of any downstream task and
                                                                        the flexibility in exploration offered by node2vec lends the learned
random walk {u, s4, s5, s6, s8, s9} of length l = 6, which results      feature representations to a wide variety of network analysis set-
                                                                        tings discussed below.
in NS(u) = {s4, s5, s6}, NS(s4) = {s5, s6, s8} and NS(s5) =
                                                                        4.1 Case Study: Les Misérables network
{s6, s8, s9}. Note that sample reuse can introduce some bias in the
                                                                           In Section 3.1 we observed that BFS and DFS strategies repre-
overall procedure. However, we observe that it greatly improves         sent extreme ends on the spectrum of embedding nodes based on
                                                                        the principles of homophily (i.e., network communities) and struc-
the efficiency.                                                         tural equivalence (i.e., structural roles of nodes). We now aim to
                                                                        empirically demonstrate this fact and show that node2vec in fact
3.2.3 The node2vec algorithm                                            can discover embeddings that obey both principles.

Algorithm 1 The node2vec algorithm.                                        We use a network where nodes correspond to characters in the
                                                                        novel Les Misérables [13] and edges connect coappearing charac-
LearnFeatures (Graph G = (V, E, W ), Dimensions d, Walks per            ters. The network has 77 nodes and 254 edges. We set d = 16
   node r, Walk length l, Context size k, Return p, In-out q)           and run node2vec to learn feature representation for every node
    = PreprocessModifiedWeights(G, p, q)                                in the network. The feature representations are clustered using k-
   G = (V, E, )                                                         means. We then visualize the original network in two dimensions
   Initialize walks to Empty                                            with nodes now assigned colors based on their clusters.
   for iter = 1 to r do
      for all nodes u  V do                                                Figure 3(top) shows the example when we set p = 1, q = 0.5.
         walk = node2vecWalk(G , u, l)                                  Notice how regions of the network (i.e., network communities) are
         Append walk to walks                                           colored using the same color. In this setting node2vec discov-
   f = StochasticGradientDescent(k, d, walks)                           ers clusters/communities of characters that frequently interact with
   return f                                                             each other in the major sub-plots of the novel. Since the edges be-
                                                                        tween characters are based on coappearances, we can conclude this
node2vecWalk (Graph G = (V, E, ), Start node u, Length l)               characterization closely relates with homophily.
   Inititalize walk to [u]
   for walk_iter = 1 to l do                                               In order to discover which nodes have the same structural roles
      curr = walk[-1]                                                   we use the same network but set p = 1, q = 2, use node2vec to get
      Vcurr = GetNeighbors(curr, G )                                    node features and then cluster the nodes based on the obtained fea-
      s = AliasSample(Vcurr, )                                          tures. Here node2vec obtains a complementary assignment of node
      Append s to walk                                                  to clusters such that the colors correspond to structural equivalence
   return walk                                                          as illustrated in Figure 3(bottom). For instance, node2vec embeds
                                                                        blue-colored nodes close together. These nodes represent charac-
   The pseudocode for node2vec, is given in Algorithm 1. In any         ters that act as bridges between different sub-plots of the novel.
random walk, there is an implicit bias due to the choice of the start   Similarly, the yellow nodes mostly represent characters that are at
node u. Since we learn representations for all nodes, we offset this    the periphery and have limited interactions. One could assign al-
bias by simulating r random walks of fixed length l starting from       ternate semantic interpretations to these clusters of nodes, but the
every node. At every step of the walk, sampling is done based on        key takeaway is that node2vec is not tied to a particular notion of
the transition probabilities vx. The transition probabilities vx for    equivalence. As we show through our experiments, these equiva-
the 2nd order Markov chain can be precomputed and hence, sam-           lence notions are commonly exhibited in most real-world networks
pling of nodes while simulating the random walk can be done ef-         and have a significant impact on the performance of the learned
ficiently in O(1) time using alias sampling. The three phases of        representations for prediction tasks.
node2vec, i.e., preprocessing to compute transition probabilities,
random walk simulations and optimization using SGD, are exe-            4.2 Experimental setup
cuted sequentially. Each phase is parallelizable and executed asyn-
chronously, contributing to the overall scalability of node2vec.           Our experiments evaluate the feature representations obtained
                                                                        through node2vec on standard supervised learning tasks: multi-
   node2vec is available at: http://snap.stanford.edu/node2vec.         label classification for nodes and link prediction for edges. For
                                                                        both tasks, we evaluate the performance of node2vec against the
3.3 Learning edge features                                              following feature learning algorithms:

   The node2vec algorithm provides a semi-supervised method to
learn rich feature representations for nodes in a network. However,
we are often interested in prediction tasks involving pairs of nodes
instead of individual nodes. For instance, in link prediction, we pre-
dict whether a link exists between two nodes in a network. Since
our random walks are naturally based on the connectivity structure

---
                                                                                Algorithm               Dataset

                                                                         Spectral Clustering      BlogCatalog PPI  Wikipedia
                                                                         DeepWalk                                    0.0395
                                                                         LINE                     0.0405 0.0681      0.1274
                                                                         node2vec                                    0.1164
                                                                         node2vec settings (p,q)  0.2110 0.1768      0.1552
                                                                         Gain of node2vec [%]                        4, 0.5
                                                                                                  0.0784 0.1447       21.8

                                                                                                  0.2581 0.1791

                                                                                                  0.25, 0.25 4, 1

                                                                                                  22.3  1.3

                                                                         Table 2: Macro-F1 scores for multilabel classification on BlogCat-
                                                                         alog, PPI (Homo sapiens) and Wikipedia word cooccurrence net-
                                                                         works with 50% of the nodes labeled for training.

Figure 3: Complementary visualizations of Les Misérables coap-           a parameter for the number of context neighborhood nodes to opti-
pearance network generated by node2vec with label colors reflect-        mize for and the greater the number, the more rounds of optimiza-
ing homophily (top) and structural equivalence (bottom).                 tion are required. This parameter is set to unity for LINE, but since
                                                                         LINE completes a single epoch quicker than other approaches, we
    · Spectral clustering [29]: This is a matrix factorization ap-       let it run for k epochs.
       proach in which we take the top d eigenvectors of the nor-
       malized Laplacian matrix of graph G as the feature vector            The parameter settings used for node2vec are in line with typical
       representations for nodes.                                        values used for DeepWalk and LINE. Specifically, we set d = 128,
                                                                         r = 10, l = 80, k = 10, and the optimization is run for a sin-
    · DeepWalk [24]: This approach learns d-dimensional feature          gle epoch. We repeat our experiments for 10 random seed initial-
       representations by simulating uniform random walks. The           izations, and our results are statistically significant with a p-value
       sampling strategy in DeepWalk can be seen as a special case       of less than 0.01.The best in-out and return hyperparameters were
       of node2vec with p = 1 and q = 1.                                 learned using 10-fold cross-validation on 10% labeled data with a
                                                                         grid search over p, q  {0.25, 0.50, 1, 2, 4}.
    · LINE [28]: This approach learns d-dimensional feature rep-
       resentations in two separate phases. In the first phase, it       4.3 Multi-label classification
       learns d/2 dimensions by BFS-style simulations over imme-
       diate neighbors of nodes. In the second phase, it learns the         In the multi-label classification setting, every node is assigned
       next d/2 dimensions by sampling nodes strictly at a 2-hop         one or more labels from a finite set L. During the training phase, we
       distance from the source nodes.                                   observe a certain fraction of nodes and all their labels. The task is
                                                                         to predict the labels for the remaining nodes. This is a challenging
   We exclude other matrix factorization approaches which have al-       task especially if L is large. We utilize the following datasets:
ready been shown to be inferior to DeepWalk [24]. We also exclude
a recent approach, GraRep [6], that generalizes LINE to incorpo-             · BlogCatalog [38]: This is a network of social relationships
rate information from network neighborhoods beyond 2-hops, but                  of the bloggers listed on the BlogCatalog website. The la-
is unable to efficiently scale to large networks.                               bels represent blogger interests inferred through the meta-
                                                                                data provided by the bloggers. The network has 10,312 nodes,
   In contrast to the setup used in prior work for evaluating sampling-         333,983 edges, and 39 different labels.
based feature learning algorithms, we generate an equal number of
samples for each method and then evaluate the quality of the ob-             · Protein-Protein Interactions (PPI) [5]: We use a subgraph of
tained features on the prediction task. In doing so, we discount for            the PPI network for Homo Sapiens. The subgraph corre-
performance gain observed purely because of the implementation                  sponds to the graph induced by nodes for which we could
language (C/C++/Python) since it is secondary to the algorithm.                 obtain labels from the hallmark gene sets [19] and repre-
Thus, in the sampling phase, the parameters for DeepWalk, LINE                  sent biological states. The network has 3,890 nodes, 76,584
and node2vec are set such that they generate equal number of sam-               edges, and 50 different labels.
ples at runtime. As an example, if K is the overall sampling budget,
then the node2vec parameters satisfy K = r · l · |V |. In the opti-          · Wikipedia [20]: This is a cooccurrence network of words
mization phase, all these benchmarks optimize using SGD with two                appearing in the first million bytes of the Wikipedia dump.
key differences that we correct for. First, DeepWalk uses hierarchi-            The labels represent the Part-of-Speech (POS) tags inferred
cal sampling to approximate the softmax probabilities with an ob-               using the Stanford POS-Tagger [32]. The network has 4,777
jective similar to the one use by node2vec. However, hierarchical               nodes, 184,812 edges, and 40 different labels.
softmax is inefficient when compared with negative sampling [22].
Hence, keeping everything else the same, we switch to negative              All these networks exhibit a fair mix of homophilic and struc-
sampling in DeepWalk which is also the de facto approximation in         tural equivalences. For example, we expect the social network of
node2vec and LINE. Second, both node2vec and DeepWalk have               bloggers to exhibit strong homophily-based relationships; however,
                                                                         there might also be some "familiar strangers", i.e., bloggers that do
                                                                         not interact but share interests and hence are structurally equivalent
                                                                         nodes. The biological states of proteins in a protein-protein interac-
                                                                         tion network also exhibit both types of equivalences. For example,
                                                                         they exhibit structural equivalence when proteins perform functions
                                                                         complementary to those of neighboring proteins, and at other times,
                                                                         they organize based on homophily in assisting neighboring proteins
                                                                         in performing similar functions. The word cooccurence network is
                                                                         fairly dense, since edges exist between words cooccuring in a 2-
                                                                         length window in the Wikipedia corpus. Hence, words having the
                                                                         same POS tags are not hard to find, lending a high degree of ho-
                                                                         mophily. At the same time, we expect some structural equivalence

---
                0.45  BlogCatalog  0.30 PPI (Homo Sapiens) 0.60                Wikipedia

                0.40               0.25                                  0.55

Micro-F1 score  0.35               0.20                                  0.50

                0.30               0.15

                0.25               0.10                                  0.45

                0.20               0.05                                  0.40

                0.15               0.00                                  0.35
                0.0 0.2 0.4 0.6 0.8 1.0 0.0 0.2 0.4 0.6 0.8 1.0 0.0 0.2 0.4 0.6 0.8 1.0

                0.30               0.30                                  0.30

Macro-F1 score  0.25               0.25                                  0.25

                0.20               0.20                                  0.20

                0.15               0.15                                  0.15

                0.10               0.10                                  0.10

                0.05               0.05                                  0.05

                0.00               0.00                                  0.00
                0.0 0.2 0.4 0.6 0.8 1.0 0.0 0.2 0.4 0.6 0.8 1.0 0.0 0.2 0.4 0.6 0.8 1.0

                      Spectral Clustering  DeepWalk                      LINE  node2vec

Figure 4: Performance evaluation of different benchmarks on varying the amount of labeled data used for training. The x axis denotes the
fraction of labeled data, whereas the y axis in the top and bottom rows denote the Micro-F1 and Macro-F1 scores respectively. DeepWalk
and node2vec give comparable performance on PPI. In all other networks, across all fractions of labeled data node2vec performs best.

in the POS tags due to syntactic grammar patterns such as nouns          we summarize the results for the Micro-F1 and Macro-F1 scores
following determiners, punctuations succeeding nouns etc.                graphically in Figure 4. Here we make similar observations. All
                                                                         methods significantly outperform Spectral clustering, DeepWalk
Experimental results. The node feature representations are input         outperforms LINE, node2vec consistently outperforms LINE and
to a one-vs-rest logistic regression classifier with L2 regularization.  achieves large improvement over DeepWalk across domains. For
The train and test data is split equally over 10 random instances. We    example, we achieve the biggest improvement over DeepWalk of
use the Macro-F1 scores for comparing performance in Table 2 and         26.7% on BlogCatalog at 70% labeled data. In the worst case, the
the relative performance gain is over the closest benchmark. The         search phase has little bearing on learned representations in which
trends are similar for Micro-F1 and accuracy and are not shown.          case node2vec is equivalent to DeepWalk. Similarly, the improve-
                                                                         ments are even more striking when compared to LINE, where in
   From the results, it is evident we can see how the added flexi-       addition to drastic gain (over 200%) on BlogCatalog, we observe
bility in exploring neighborhoods allows node2vec to outperform          high magnitude improvements upto 41.1% on other datasets such
the other benchmark algorithms. In BlogCatalog, we can discover          as PPI while training on just 10% labeled data.
the right mix of homophily and structural equivalence by setting
parameters p and q to low values, giving us 22.3% gain over Deep-        4.4 Parameter sensitivity
Walk and 229.2% gain over LINE in Macro-F1 scores. LINE showed
worse performance than expected, which can be explained by its              The node2vec algorithm involves a number of parameters and
inability to reuse samples, a feat that can be easily done using the     in Figure 5a, we examine how the different choices of parameters
random walk methods. Even in our other two networks, where we            affect the performance of node2vec on the BlogCatalog dataset us-
have a mix of equivalences present, the semi-supervised nature of        ing a 50-50 split between labeled and unlabeled data. Except for the
node2vec can help us infer the appropriate degree of exploration         parameter being tested, all other parameters assume default values.
necessary for feature learning. In the case of PPI network, the best     The default values for p and q are set to unity.
exploration strategy (p = 4, q = 1) turns out to be virtually indis-
tinguishable from DeepWalk's uniform (p = 1, q = 1) exploration             We measure the Macro-F1 score as a function of parameters p
giving us only a slight edge over DeepWalk by avoiding redudancy         and q. The performance of node2vec improves as the in-out pa-
in already visited nodes through a high p value, but a convincing        rameter p and the return parameter q decrease. This increase in
23.8% gain over LINE in Macro-F1 scores. However, in general,            performance can be based on the homophilic and structural equiva-
the uniform random walks can be much worse than the exploration          lences we expect to see in BlogCatalog. While a low q encourages
strategy learned by node2vec. As we can see in the Wikipedia word        outward exploration, it is balanced by a low p which ensures that
cooccurrence network, uniform walks cannot guide the search pro-         the walk does not go too far from the start node.
cedure towards the best samples and hence, we achieve a gain of
21.8% over DeepWalk and 33.2% over LINE.                                    We also examine how the number of features d and the node's
                                                                         neighborhood parameters (number of walks r, walk length l, and
   For a more fine-grained analysis, we also compare performance         neighborhood size k) affect the performance. We observe that per-
while varying the train-test split from 10% to 90%, while learn-         formance tends to saturate once the dimensions of the representa-
ing parameters p and q on 10% of the data as before. For brevity,        tions reaches around 100. Similarly, we observe that increasing
                                                                         the number and length of walks per source improves performance,

---
0.28 0.28                             0.28 0.28                 0.28                                                                        0.30

0.26 0.26                             0.26 0.26                 0.26                                                                        0.25
Macro-F1 score                                                                                                              Macro-F1 score
       Macro-F1 score0.24 0.24        0.24 0.24                 0.24                                                                        0.20

0.22 0.22                             0.22 0.22                 0.22                                                                        0.15

0.20 0.20                             0.20 0.20                 0.20                                                                        0.10

0.18 0.18                             0.18 0.18                 0.18                                                                        0.05

0.16 0.16                             0.16 0.16                 0.16                                                                        0.00
                                                                                                                                                   0.0 0.1 0.2 0.3 0.4 0.5 0.6
3 2 3 1 2 0 1 1 0 2 1 3 2 33 2 3 1 20 11 0 2 1 3 2 3 3 4 5 6 7 8 9
                       log2 p log2 p             log2 q log2 q                                             log2 d                              Fraction of missing edges

0.28 0.28                             0.28 0.28                 0.28                                                                        0.30

0.26 0.26                             0.26 0.26                 0.26                                                        Macro-F1 score  0.25
Macro-F1 score                                                                                                                              0.20
0.24 0.24Macro-F1 score               0.24 0.24                 0.24                                                                        0.15
                                                                                                                                            0.10
0.22 0.22                             0.22 0.22                 0.22                                                                        0.05
                                                                                                                                            0.00
0.20 0.20                             0.20 0.20                 0.20
                                                                                                                                                   0.0 0.1 0.2 0.3 0.4 0.5 0.6
0.18 0.18                             0.18 0.18                 0.18
                                                                                                                                              Fraction of additional edges
0.16 0.16                             0.16 0.16                 0.16

                       6 8 160 182 104 126 148 1260 18 2300 40 530 640 750 860 970 1800019100 1001180 10 12 14 16 18 20
NumbNeur mofbwear lokfswpaelrknsopdeer,nrode, rLengthLeonfgwthalko,f lwalk, l  Context size, k

                                                 (a)                                                                                              (b)

                       Figure 5: (a). Parameter sensitivity (b). Perturbation analysis for multilabel classification on the BlogCatalog network.

which is not surprising since we have a greater overall sampling                                        4          sampling + optimization time
budget K to learn representations. Both these parameters have a
relatively high impact on the performance of the method. Interest-                                                 sampling time
ingly, the context size, k also improves performance at the cost of
increased optimization time. However, the performance differences              log10 time (in seconds)  3
are not that large in this case.

4.5 Perturbation Analysis                                                                               2

   For many real-world networks, we do not have access to accurate                                      1
information about the network structure. We performed a pertur-
bation study where we analyzed the performance of node2vec for                                          0
two imperfect information scenarios related to the edge structure
in the BlogCatalog network. In the first scenario, we measure per-                                         1       2     3                  4  5       6  7
formace as a function of the fraction of missing edges (relative to                                                         log10 nodes
the full network). The missing edges are chosen randomly, subject
to the constraint that the number of connected components in the               Figure 6: Scalability of node2vec on Erdos-Renyi graphs with an
network remains fixed. As we can see in Figure 5b(top), the de-                average degree of 10.
crease in Macro-F1 score as the fraction of missing edges increases
is roughly linear with a small slope. Robustness to missing edges              of 10. In Figure 6, we empirically observe that node2vec scales lin-
in the network is especially important in cases where the graphs               early with increase in number of nodes generating representations
are evolving over time (e.g., citation networks), or where network             for one million nodes in less than four hours. The sampling pro-
construction is expensive (e.g., biological networks).                         cedure comprises of preprocessing for computing transition proba-
                                                                               bilities for our walk (negligibly small) and simulation of random
   In the second perturbation setting, we have noisy edges between             walks. The optimization phase is made efficient using negative
randomly selected pairs of nodes in the network. As shown in                   sampling [22] and asynchronous SGD [26].
Figure 5b(bottom), the performance of node2vec declines slightly
faster initially when compared with the setting of missing edges,                 Many ideas from prior work serve as useful pointers in mak-
however, the rate of decrease in Macro-F1 score gradually slows                ing the sampling procedure computationally efficient. We showed
down over time. Again, the robustness of node2vec to false edges               how random walks, also used in DeepWalk [24], allow the sampled
is useful in several situations such as sensor networks where the              nodes to be reused as neighborhoods for different source nodes ap-
measurements used for constructing the network are noisy.                      pearing in the walk. Alias sampling allows our walks to general-
                                                                               ize to weighted networks, with little preprocessing [28]. Though
4.6 Scalability                                                                we are free to set the search parameters based on the underlying
                                                                               task and domain at no additional cost, learning the best settings of
   To test for scalability, we learn node representations using node2vec
with default parameter values for Erdos-Renyi graphs with increas-
ing sizes from 100 to 1,000,000 nodes and constant average degree

---
Score                         Definition                                Op  Algorithm         Dataset
Common Neighbors
Jaccard's Coefficient     | N (u)  N (v) |                                                    Facebook PPI arXiv
Adamic-Adar Score
Preferential Attachment        |N (u)N (v)|                                 Common Neighbors 0.8100 0.7142 0.8153

                               |N (u)N (v)|                                 Jaccard's Coefficient 0.8880 0.7018 0.8067
                                                        1
                                                                            Adamic-Adar       0.8289 0.7126 0.8315
                         tN (u)N (v) log|N (t)|
                                                                            Pref. Attachment  0.7137 0.6670 0.6996
                         | N (u) | · | N (v) |

Table 3: Link prediction heuristic scores for node pair (u, v) with         Spectral Clustering 0.5960 0.6588 0.5812
immediate neighbor sets N (u) and N (v) respectively.
                                                                        (a) DeepWalk          0.7238 0.6923 0.7066

our search parameters adds an overhead. However, as our exper-              LINE              0.7029 0.6330 0.6516
iments confirm, this overhead is minimal since node2vec is semi-
supervised and hence, can learn these parameters efficiently with           node2vec          0.7266 0.7543 0.7221
very little labeled data.
                                                                            Spectral Clustering 0.6192 0.4920 0.5740
4.7 Link prediction
                                                                        (b) DeepWalk          0.9680 0.7441 0.9340
   In link prediction, we are given a network with a certain frac-
tion of edges removed, and we would like to predict these missing           LINE              0.9490 0.7249 0.8902
edges. We generate the labeled dataset of edges as follows: To ob-
tain positive examples, we remove 50% of edges chosen randomly              node2vec          0.9680 0.7719 0.9366
from the network while ensuring that the residual network obtained
after the edge removals is connected, and to generate negative ex-          Spectral Clustering 0.7200 0.6356 0.7099
amples, we randomly sample an equal number of node pairs from
the network which have no edge connecting them.                         (c) DeepWalk          0.9574 0.6026 0.8282

   Since none of feature learning algorithms have been previously           LINE              0.9483 0.7024 0.8809
used for link prediction, we additionally evaluate node2vec against
some popular heuristic scores that achieve good performance in              node2vec          0.9602 0.6292 0.8468
link prediction. The scores we consider are defined in terms of the
neighborhood sets of the nodes constituting the pair (see Table 3).         Spectral Clustering 0.7107 0.6026 0.6765
We test our benchmarks on the following datasets:
                                                                        (d) DeepWalk          0.9584 0.6118 0.8305
    · Facebook [14]: In the Facebook network, nodes represent
       users, and edges represent a friendship relation between any         LINE              0.9460 0.7106 0.8862
       two users. The network has 4,039 nodes and 88,234 edges.
                                                                            node2vec          0.9606 0.6236 0.8477
    · Protein-Protein Interactions (PPI) [5]: In the PPI network for
       Homo Sapiens, nodes represent proteins, and an edge indi-        Table 4: Area Under Curve (AUC) scores for link prediction. Com-
       cates a biological interaction between a pair of proteins. The   parison with popular baselines and embedding based methods boot-
       network has 19,706 nodes and 390,633 edges.                      stapped using binary operators: (a) Average, (b) Hadamard, (c)
                                                                        Weighted-L1, and (d) Weighted-L2 (See Table 1 for definitions).
    · arXiv ASTRO-PH [14]: This is a collaboration network gen-
       erated from papers submitted to the e-print arXiv where nodes    the exploration-exploitation trade-off. Additionally, it provides a
       represent scientists, and an edge is present between two sci-    degree of interpretability to the learned representations when ap-
       entists if they have collaborated in a paper. The network has    plied for a prediction task. For instance, we observed that BFS can
       18,722 nodes and 198,110 edges.                                  explore only limited neighborhoods. This makes BFS suitable for
                                                                        characterizing structural equivalences in network that rely on the
Experimental results. We summarize our results for link pre-            immediate local structure of nodes. On the other hand, DFS can
diction in Table 4. The best p and q parameter settings for each        freely explore network neighborhoods which is important in dis-
node2vec entry are omitted for ease of presentation. A general ob-      covering homophilous communities at the cost of high variance.
servation we can draw from the results is that the learned feature
representations for node pairs significantly outperform the heuris-        Both DeepWalk and LINE can be seen as rigid search strategies
tic benchmark scores with node2vec achieving the best AUC im-           over networks. DeepWalk [24] proposes search using uniform ran-
provement on 12.6% on the arXiv dataset over the best performing        dom walks. The obvious limitation with such a strategy is that it
baseline (Adamic-Adar [1]).                                             gives us no control over the explored neighborhoods. LINE [28]
                                                                        proposes primarily a breadth-first strategy, sampling nodes and op-
   Amongst the feature learning algorithms, node2vec outperforms        timizing the likelihood independently over only 1-hop and 2-hop
both DeepWalk and LINE in all networks with gain up to 3.8% and         neighbors. The effect of such an exploration is easier to charac-
6.5% respectively in the AUC scores for the best possible choices       terize, but it is restrictive and provides no flexibility in exploring
of the binary operator for each algorithm. When we look at opera-       nodes at further depths. In contrast, the search strategy in node2vec
tors individually (Table 1), node2vec outperforms DeepWalk and          is both flexible and controllable exploring network neighborhoods
LINE barring a couple of cases involving the Weighted-L1 and            through parameters p and q. While these search parameters have in-
Weighted-L2 operators in which LINE performs better. Overall,           tuitive interpretations, we obtain best results on complex networks
the Hadamard operator when used with node2vec is highly stable          when we can learn them directly from data. From a practical stand-
and gives the best performance on average across all networks.          point, node2vec is scalable and robust to perturbations.

5. DISCUSSION AND CONCLUSION                                               We showed how extensions of node embeddings to link predic-
                                                                        tion outperform popular heuristic scores designed specifically for
   In this paper, we studied feature learning in networks as a search-  this task. Our method permits additional binary operators beyond
based optimization problem. This perspective gives us multiple ad-      those listed in Table 1. As a future work, we would like to explore
vantages. It can explain classic search strategies on the basis of      the reasons behind the success of Hadamard operator over oth-
                                                                        ers, as well as establish interpretable equivalence notions for edges
                                                                        based on the search parameters. Future extensions of node2vec
                                                                        could involve networks with special structure such as heteroge-
                                                                        neous information networks, networks with explicit domain fea-
                                                                        tures for nodes and edges and signed-edge networks. Continuous
                                                                        feature representations are the backbone of many deep learning al-
                                                                        gorithms, and it would be interesting to use node2vec representa-
                                                                        tions as building blocks for end-to-end deep learning on graphs.

---
Acknowledgements. We are thankful to Austin Benson, Will Hamil-      [19] A. Liberzon, A. Subramanian, R. Pinchback,
ton, Rok Sosic, Marinka Zitnik as well as the anonymous review-            H. Thorvaldsdóttir, P. Tamayo, and J. P. Mesirov. Molecular
ers for their helpful comments. This research has been supported           signatures database (MSigDB) 3.0. Bioinformatics,
in part by NSF CNS-1010921, IIS-1149837, NIH BD2K, ARO                     27(12):1739­1740, 2011.
MURI, DARPA XDATA, DARPA SIMPLEX, Stanford Data Sci-
ence Initiative, Boeing, Lightspeed, SAP, and Volkswagen.            [20] M. Mahoney. Large text compression benchmark.
                                                                           www.mattmahoney.net/dc/textdata, 2011.
6. REFERENCES
                                                                     [21] T. Mikolov, K. Chen, G. Corrado, and J. Dean. Efficient
 [1] L. A. Adamic and E. Adar. Friends and neighbors on the                estimation of word representations in vector space. In ICLR,
      web. Social networks, 25(3):211­230, 2003.                           2013.

 [2] L. Backstrom and J. Leskovec. Supervised random walks:          [22] T. Mikolov, I. Sutskever, K. Chen, G. S. Corrado, and
      predicting and recommending links in social networks. In             J. Dean. Distributed representations of words and phrases
      WSDM, 2011.                                                          and their compositionality. In NIPS, 2013.

 [3] M. Belkin and P. Niyogi. Laplacian eigenmaps and spectral       [23] J. Pennington, R. Socher, and C. D. Manning. GloVe: Global
      techniques for embedding and clustering. In NIPS, 2001.              vectors for word representation. In EMNLP, 2014.

 [4] Y. Bengio, A. Courville, and P. Vincent. Representation         [24] B. Perozzi, R. Al-Rfou, and S. Skiena. DeepWalk: Online
      learning: A review and new perspectives. IEEE TPAMI,                 learning of social representations. In KDD, 2014.
      35(8):1798­1828, 2013.
                                                                     [25] P. Radivojac, W. T. Clark, T. R. Oron, A. M. Schnoes,
 [5] B.-J. Breitkreutz, C. Stark, T. Reguly, L. Boucher,                   T. Wittkop, A. Sokolov, K. Graim, C. Funk, Verspoor, et al.
      A. Breitkreutz, M. Livstone, R. Oughtred, D. H. Lackner,             A large-scale evaluation of computational protein function
      J. Bähler, V. Wood, et al. The BioGRID interaction database.         prediction. Nature methods, 10(3):221­227, 2013.
      Nucleic acids research, 36:D637­D640, 2008.
                                                                     [26] B. Recht, C. Re, S. Wright, and F. Niu. Hogwild!: A
 [6] S. Cao, W. Lu, and Q. Xu. GraRep: Learning Graph                      lock-free approach to parallelizing stochastic gradient
      Representations with global structural information. In CIKM,         descent. In NIPS, 2011.
      2015.
                                                                     [27] S. T. Roweis and L. K. Saul. Nonlinear dimensionality
 [7] S. Fortunato. Community detection in graphs. Physics                  reduction by locally linear embedding. Science,
      Reports, 486(3-5):75 ­ 174, 2010.                                    290(5500):2323­2326, 2000.

 [8] B. Gallagher and T. Eliassi-Rad. Leveraging                     [28] J. Tang, M. Qu, M. Wang, M. Zhang, J. Yan, and Q. Mei.
      label-independent features for classification in sparsely            LINE: Large-scale Information Network Embedding. In
      labeled networks: An empirical study. In Lecture Notes in            WWW, 2015.
      Computer Science: Advances in Social Network Mining and
      Analysis. Springer, 2009.                                      [29] L. Tang and H. Liu. Leveraging social media networks for
                                                                           classification. Data Mining and Knowledge Discovery,
 [9] Z. S. Harris. Word. Distributional Structure,                         23(3):447­478, 2011.
      10(23):146­162, 1954.
                                                                     [30] J. B. Tenenbaum, V. De Silva, and J. C. Langford. A global
[10] K. Henderson, B. Gallagher, T. Eliassi-Rad, H. Tong,                  geometric framework for nonlinear dimensionality reduction.
      S. Basu, L. Akoglu, D. Koutra, C. Faloutsos, and L. Li.              Science, 290(5500):2319­2323, 2000.
      RolX: structural role extraction & mining in large graphs. In
      KDD, 2012.                                                     [31] F. Tian, B. Gao, Q. Cui, E. Chen, and T.-Y. Liu. Learning
                                                                           deep representations for graph clustering. In AAAI, 2014.
[11] K. Henderson, B. Gallagher, L. Li, L. Akoglu, T. Eliassi-Rad,
      H. Tong, and C. Faloutsos. It's who you know: graph mining     [32] K. Toutanova, D. Klein, C. D. Manning, and Y. Singer.
      using recursive structural features. In KDD, 2011.                   Feature-rich part-of-speech tagging with a cyclic dependency
                                                                           network. In NAACL, 2003.
[12] P. D. Hoff, A. E. Raftery, and M. S. Handcock. Latent space
      approaches to social network analysis. J. of the American      [33] G. Tsoumakas and I. Katakis. Multi-label classification: An
      Statistical Association, 2002.                                       overview. Dept. of Informatics, Aristotle University of
                                                                           Thessaloniki, Greece, 2006.
[13] D. E. Knuth. The Stanford GraphBase: a platform for
      combinatorial computing, volume 37. Addison-Wesley             [34] A. Vazquez, A. Flammini, A. Maritan, and A. Vespignani.
      Reading, 1993.                                                       Global protein function prediction from protein-protein
                                                                           interaction networks. Nature biotechnology, 21(6):697­700,
[14] J. Leskovec and A. Krevl. SNAP Datasets: Stanford large               2003.
      network dataset collection. http://snap.stanford.edu/data,
      June 2014.                                                     [35] S. Yan, D. Xu, B. Zhang, H.-J. Zhang, Q. Yang, and S. Lin.
                                                                           Graph embedding and extensions: a general framework for
[15] K. Li, J. Gao, S. Guo, N. Du, X. Li, and A. Zhang. LRBM: A            dimensionality reduction. IEEE TPAMI, 29(1):40­51, 2007.
      restricted boltzmann machine based approach for
      representation learning on linked data. In ICDM, 2014.         [36] J. Yang and J. Leskovec. Overlapping communities explain
                                                                           core-periphery organization of networks. Proceedings of the
[16] X. Li, N. Du, H. Li, K. Li, J. Gao, and A. Zhang. A deep              IEEE, 102(12):1892­1902, 2014.
      learning approach to link prediction in dynamic networks. In
      ICDM, 2014.                                                    [37] S.-H. Yang, B. Long, A. Smola, N. Sadagopan, Z. Zheng,
                                                                           and H. Zha. Like like alike: joint friendship and interest
[17] Y. Li, D. Tarlow, M. Brockschmidt, and R. Zemel. Gated                propagation in social networks. In WWW, 2011.
      graph sequence neural networks. In ICLR, 2016.
                                                                     [38] R. Zafarani and H. Liu. Social computing data repository at
[18] D. Liben-Nowell and J. Kleinberg. The link-prediction                 ASU, 2009.
      problem for social networks. J. of the American society for
      information science and technology, 58(7):1019­1031, 2007.     [39] S. Zhai and Z. Zhang. Dropout training of matrix
                                                                           factorization and autoencoder for link prediction in sparse
                                                                           graphs. In SDM, 2015.

---
