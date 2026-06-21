                                       JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                      1

                                       A Comprehensive Survey on Graph Neural
                                                           Networks

                                                   Zonghan Wu, Shirui Pan, Member, IEEE, Fengwen Chen, Guodong Long,
                                                       Chengqi Zhang, Senior Member, IEEE, Philip S. Yu, Fellow, IEEE

arXiv:1901.00596v4 [cs.LG] 4 Dec 2019     Abstract--Deep learning has revolutionized many machine                     example, we can represent an image as a regular grid in
                                       learning tasks in recent years, ranging from image classification              the Euclidean space. A convolutional neural network (CNN)
                                       and video processing to speech recognition and natural language                is able to exploit the shift-invariance, local connectivity, and
                                       understanding. The data in these tasks are typically represented               compositionality of image data [9]. As a result, CNNs can
                                       in the Euclidean space. However, there is an increasing number                 extract local meaningful features that are shared with the entire
                                       of applications where data are generated from non-Euclidean do-                data sets for various image analysis.
                                       mains and are represented as graphs with complex relationships
                                       and interdependency between objects. The complexity of graph                      While deep learning effectively captures hidden patterns of
                                       data has imposed significant challenges on existing machine                    Euclidean data, there is an increasing number of applications
                                       learning algorithms. Recently, many studies on extending deep                  where data are represented in the form of graphs. For ex-
                                       learning approaches for graph data have emerged. In this survey,               amples, in e-commence, a graph-based learning system can
                                       we provide a comprehensive overview of graph neural networks                   exploit the interactions between users and products to make
                                       (GNNs) in data mining and machine learning fields. We propose                  highly accurate recommendations. In chemistry, molecules
                                       a new taxonomy to divide the state-of-the-art graph neural                     are modeled as graphs, and their bioactivity needs to be
                                       networks into four categories, namely recurrent graph neural                   identified for drug discovery. In a citation network, papers
                                       networks, convolutional graph neural networks, graph autoen-                   are linked to each other via citationships and they need to
                                       coders, and spatial-temporal graph neural networks. We further                 be categorized into different groups. The complexity of graph
                                       discuss the applications of graph neural networks across various               data has imposed significant challenges on existing machine
                                       domains and summarize the open source codes, benchmark data                    learning algorithms. As graphs can be irregular, a graph may
                                       sets, and model evaluation of graph neural networks. Finally,                  have a variable size of unordered nodes, and nodes from a
                                       we propose potential research directions in this rapidly growing               graph may have a different number of neighbors, resulting
                                       field.                                                                         in some important operations (e.g., convolutions) being easy
                                                                                                                      to compute in the image domain, but difficult to apply to
                                          Index Terms--Deep Learning, graph neural networks, graph                    the graph domain. Furthermore, a core assumption of existing
                                       convolutional networks, graph representation learning, graph                   machine learning algorithms is that instances are independent
                                       autoencoder, network embedding                                                 of each other. This assumption no longer holds for graph data
                                                                                                                      because each instance (node) is related to others by links of
                                                                 I. INTRODUCTION                                      various types, such as citations, friendships, and interactions.

                                       T HE recent success of neural networks has boosted re-                            Recently, there is increasing interest in extending deep
                                             search on pattern recognition and data mining. Many                      learning approaches for graph data. Motivated by CNNs,
                                       machine learning tasks such as object detection [1], [2],                      RNNs, and autoencoders from deep learning, new general-
                                       machine translation [3], [4], and speech recognition [5], which                izations and definitions of important operations have been
                                       once heavily relied on handcrafted feature engineering to                      rapidly developed over the past few years to handle the com-
                                       extract informative feature sets, has recently been revolution-                plexity of graph data. For example, a graph convolution can
                                       ized by various end-to-end deep learning paradigms, e.g.,                      be generalized from a 2D convolution. As illustrated in Figure
                                       convolutional neural networks (CNNs) [6], recurrent neural                     1, an image can be considered as a special case of graphs
                                       networks (RNNs) [7], and autoencoders [8]. The success of                      where pixels are connected by adjacent pixels. Similar to 2D
                                       deep learning in many domains is partially attributed to the                   convolution, one may perform graph convolutions by taking
                                       rapidly developing computational resources (e.g., GPU), the                    the weighted average of a node's neighborhood information.
                                       availability of big training data, and the effectiveness of deep
                                       learning to extract latent representations from Euclidean data                    There are a limited number of existing reviews on the topic
                                       (e.g., images, text, and videos). Taking image data as an                      of graph neural networks (GNNs). Using the term geometric
                                                                                                                      deep learning, Bronstein et al. [9] give an overview of deep
                                          Z. Wu, F. Chen, G. Long, C. Zhang are with Centre for Artificial Intelli-   learning methods in the non-Euclidean domain, including
                                       gence, FEIT, University of Technology Sydney, NSW 2007, Australia (E-          graphs and manifolds. Although it is the first review on GNNs,
                                       mail: zonghan.wu-3@student.uts.edu.au; fengwen.chen@student.uts.edu.au;        this survey mainly reviews convolutional GNNs. Hamilton
                                       guodong.long@uts.edu.au; chengqi.zhang@uts.edu.au).                            et al. [10] cover a limited number of GNNs with a focus
                                                                                                                      on addressing the problem of network embedding. Battaglia
                                          S. Pan is with Faculty of Information Technology, Monash University,        et al. [11] position graph networks as the building blocks
                                       Clayton, VIC 3800, Australia (Email: shirui.pan@monash.edu).

                                          P. S. Yu is with Department of Computer Science, University of Illinois at
                                       Chicago, Chicago, IL 60607-7053, USA (Email: psyu@uic.edu)

                                          Corresponding author: Shirui Pan.
                                          Manuscript received Dec xx, 2018; revised Dec xx, 201x.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019             2

                                                                       organized as follows. Section II outlines the background of
                                                                       graph neural networks, lists commonly used notations, and
                                                                       defines graph-related concepts. Section III clarifies the cate-
                                                                       gorization of graph neural networks. Section IV-VII provides
                                                                       an overview of graph neural network models. Section VIII
                                                                       presents a collection of applications across various domains.
                                                                       Section IX discusses the current challenges and suggests future
                                                                       directions. Section X summarizes the paper.

(a) 2D Convolution. Analogous       (b) Graph Convolution. To get a                    II. BACKGROUND & DEFINITION
to a graph, each pixel in an image  hidden representation of the red
is taken as a node where neigh-     node, one simple solution of the      In this section, we outline the background of graph neural
bors are determined by the filter   graph convolutional operation is   networks, list commonly used notations, and define graph-
size. The 2D convolution takes      to take the average value of the   related concepts.
the weighted average of pixel val-  node features of the red node
ues of the red node along with      along with its neighbors. Differ-  A. Background
its neighbors. The neighbors of a   ent from image data, the neigh-
node are ordered and have a fixed   bors of a node are unordered and      A brief history of graph neural networks (GNNs) Sper-
size.                               variable in size.                  duti et al. (1997) [13] first applied neural networks to directed
                                                                       acyclic graphs, which motivated early studies on GNNs. The
Fig. 1: 2D Convolution vs. Graph Convolution.                          notion of graph neural networks was initially outlined in Gori
                                                                       et al. (2005) [14] and further elaborated in Scarselli et al.
for learning from relational data, reviewing part of GNNs              (2009) [15], and Gallicchio et al. (2010) [16]. These early stud-
under a unified framework. Lee et al. [12] conduct a partial           ies fall into the category of recurrent graph neural networks
survey of GNNs which apply different attention mechanisms.             (RecGNNs). They learn a target node's representation by
In summary, existing surveys only include some of the GNNs             propagating neighbor information in an iterative manner until
and examine a limited number of works, thereby missing                 a stable fixed point is reached. This process is computationally
the most recent development of GNNs. Our survey provides               expensive, and recently there have been increasing efforts to
a comprehensive overview of GNNs, for both interested re-              overcome these challenges [17], [18].
searchers who want to enter this rapidly developing field and
experts who would like to compare GNN models. To cover a                  Encouraged by the success of CNNs in the computer
broader range of methods, this survey considers GNNs as all            vision domain, a large number of methods that re-define the
deep learning approaches for graph data.                               notion of convolution for graph data are developed in parallel.
                                                                       These approaches are under the umbrella of convolutional
   Our contributions Our paper makes notable contributions             graph neural networks (ConvGNNs). ConvGNNs are divided
summarized as follows:                                                 into two main streams, the spectral-based approaches and
                                                                       the spatial-based approaches. The first prominent research
   · New taxonomy We propose a new taxonomy of graph                   on spectral-based ConvGNNs was presented by Bruna et al.
      neural networks. Graph neural networks are categorized           (2013) [19], which developed a graph convolution based on
      into four groups: recurrent graph neural networks, convo-        the spectral graph theory. Since this time, there have been
      lutional graph neural networks, graph autoencoders, and          increasing improvements, extensions, and approximations on
      spatial-temporal graph neural networks.                          spectral-based ConvGNNs [20], [21], [22], [23]. The research
                                                                       of spatial-based ConvGNNs started much earlier than spectral-
   · Comprehensive review We provide the most compre-                  based ConvGNNs. In 2009, Micheli et al. [24] first addressed
      hensive overview of modern deep learning techniques for          graph mutual dependency by architecturally composite non-
      graph data. For each type of graph neural network, we            recursive layers while inheriting ideas of message passing
      provide detailed descriptions on representative models,          from RecGNNs. However, the importance of this work was
      make the necessary comparison, and summarise the cor-            overlooked. Until recently, many spatial-based ConvGNNs
      responding algorithms.                                           (e.g., [25], [26], [27]) emerged. The timeline of representative
                                                                       RecGNNs and ConvGNNs is shown in the first column of Ta-
   · Abundant resources We collect abundant resources on               ble II. Apart from RecGNNs and ConvGNNs, many alternative
      graph neural networks, including state-of-the-art models,        GNNs have been developed in the past few years, including
      benchmark data sets, open-source codes, and practical            graph autoencoders (GAEs) and spatial-temporal graph neural
      applications. This survey can be used as a hands-on guide        networks (STGNNs). These learning frameworks can be built
      for understanding, using, and developing different deep          on RecGNNs, ConvGNNs, or other neural architectures for
      learning approaches for various real-life applications.          graph modeling. Details on the categorization of these methods
                                                                       are given in Section III.
   · Future directions We discuss theoretical aspects of
      graph neural networks, analyze the limitations of exist-            Graph neural networks vs. network embedding The
      ing methods, and suggest four possible future research           research on GNNs is closely related to graph embedding or
      directions in terms of model depth, scalability trade-off,
      heterogeneity, and dynamicity.

   Organization of our survey The rest of this survey is

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                             3

network embedding, another topic which attracts increasing        TABLE I: Commonly used notations.
attention from both the data mining and machine learning com-
munities [10], [28], [29], [30], [31], [32]. Network embedding    Notations    Descriptions
aims at representing network nodes as low-dimensional vector
representations, preserving both network topology structure       |·|          The length of a set.
and node content information, so that any subsequent graph
analytics task such as classification, clustering, and recom-     G            Element-wise product.
mendation can be easily performed using simple off-the-shelf      V
machine learning algorithms (e.g., support vector machines for    v            A graph.
classification). Meanwhile, GNNs are deep learning models         E
aiming at addressing graph-related tasks in an end-to-end man-    eij          The set of nodes in a graph.
ner. Many GNNs explicitly extract high-level representations.     N (v)
The main distinction between GNNs and network embedding           A            A node v  V .
is that GNNs are a group of neural network models which are       AT
designed for various tasks while network embedding covers         An, n  Z     The set of edges in a graph.
various kinds of methods targeting the same task. Therefore,      [A, B]
GNNs can address the network embedding problem through            D            An edge eij  E.
a graph autoencoder framework. On the other hand, network                      The neighbors of a node v.
embedding contains other non-deep learning methods such as        n
matrix factorization [33], [34] and random walks [35].            m            The graph adjacency matrix.
                                                                  d
   Graph neural networks vs. graph kernel methods Graph           b            The transpose of the matrix A.
kernels are historically dominant techniques to solve the         c
problem of graph classification [36], [37], [38]. These methods   X  Rn×d      The nth power of A.
employ a kernel function to measure the similarity between        x  Rn
pairs of graphs so that kernel-based algorithms like support      xv  Rd       The concatenation of A and B.        n    Aij  .
vector machines can be used for supervised learning on graphs.    Xe  Rm×c     The degree matrix of A. Dii =        j=1
Similar to GNNs, graph kernels can embed graphs or nodes          xe(v,u)  Rc  The number of nodes, n = |V |.
into vector spaces by a mapping function. The difference is       X(t)  Rn×d
that this mapping function is deterministic rather than learn-    H  Rn×b      The number of edges, m = |E|.
able. Due to a pair-wise similarity calculation, graph kernel     hv  Rb
methods suffer significantly from computational bottlenecks.      k            The dimension of a node feature vector.
GNNs, on one hand, directly perform graph classification          t
based on the extracted graph representations and therefore are    (·)          The dimension of a hidden node feature vector.
much more efficient than graph kernel methods. For a further      h(·)
review of graph kernel methods, we refer the readers to [39].     W, , w,      The dimension of an edge feature vector.

B. Definition                                                                  The feature matrix of a graph.

   Throughout this paper, we use bold uppercase characters to                  The feature vector of a graph in the case of d = 1.
denote matrices and bold lowercase characters denote vectors.
Unless particularly specified, the notations used in this paper                The feature vector of the node v.
are illustrated in Table I. Now we define the minimal set of
definitions required to understand this paper.                                 The edge feature matrix of a graph.

   Definition 1 (Graph): A graph is represented as G = (V, E)                  The edge feature vector of the edge (v, u).
where V is the set of vertices or nodes (we will use nodes
throughout the paper), and E is the set of edges. Let vi                       The node feature matrix of a graph at the time step t.
V to denote a node and eij = (vi, vj)  E to denote an                          The node hidden feature matrix.
edge pointing from vj to vi. The neighborhood of a node v                      The hidden feature vector of node v.
is defined as N (v) = {u  V |(v, u)  E}. The adjacency                         The layer index
matrix A is a n × n matrix with Aij = 1 if eij  E and                          The time step/iteration index
Aij = 0 if eij / E. A graph may have node attributes X                         The sigmoid activation function.
1, where X  Rn×d is a node feature matrix with xv  Rd                          The tangent hyperbolic activation function.
representing the feature vector of a node v. Meanwhile, a graph                Learnable model parameters.
may have edge attributes Xe, where Xe  Rm×c is an edge
feature matrix with xev,u  Rc representing the feature vector        Definition 2 (Directed Graph): A directed graph is a graph
of an edge (v, u).                                                with all edges directed from one node to another. An undi-
                                                                  rected graph is considered as a special case of directed graphs
   1Such graph is referred to an attributed graph in literature.  where there is a pair of edges with inverse directions if two
                                                                  nodes are connected. A graph is undirected if and only if the
                                                                  adjacency matrix is symmetric.

                                                                     Definition 3 (Spatial-Temporal Graph): A spatial-temporal
                                                                  graph is an attributed graph where the node attributes change
                                                                  dynamically over time. The spatial-temporal graph is defined
                                                                  as G(t) = (V, E, X(t)) with X(t)  Rn×d.

                                                                            III. CATEGORIZATION AND FRAMEWORKS

                                                                     In this section, we present our taxonomy of graph neural
                                                                  networks (GNNs), as shown in Table II. We categorize graph
                                                                  neural networks (GNNs) into recurrent graph neural net-
                                                                  works (RecGNNs), convolutional graph neural networks (Con-
                                                                  vGNNs), graph autoencoders (GAEs), and spatial-temporal
                                                                  graph neural networks (STGNNs). Figure 2 gives examples
                                                                  of various model architectures. In the following, we give a
                                                                  brief introduction of each category.

                                                                  A. Taxonomy of Graph Neural Networks (GNNs)

                                                                  Recurrent graph neural networks (RecGNNs) mostly are
                                                                  pioneer works of graph neural networks. RecGNNs aim to
                                                                  learn node representations with recurrent neural architectures.
                                                                  They assume a node in a graph constantly exchanges informa-
                                                                  tion/message with its neighbors until a stable equilibrium is

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                               4

TABLE II: Taxonomy and representative publications of Graph Neural Networks (GNNs)

Category                                                    Spectral methods   Publications
Recurrent Graph Neural Networks (RecGNNs)                   Spatial methods
                                                                               [15], [16], [17], [18]
Convolutional Graph Neural Networks (ConvGNNs)              Network Embedding
                                                            Graph Generation   [19], [20], [21], [22], [23], [40], [41]
Graph Autoencoders (GAEs)                                                      [24], [25], [26], [27], [42], [43], [44]
Spatial-temporal Graph Neural Networks (STGNNs)                                [45], [46], [47], [48], [49], [50], [51]
                                                                               [52], [53], [54], [55], [56], [57], [58]

                                                                               [59], [60], [61], [62], [63], [64]
                                                                               [65], [66], [67], [68], [69], [70]

                                                                               [71], [72], [73], [74], [75], [76], [77]

reached. RecGNNs are conceptually important and inspired             · Edge-level outputs relate to the edge classification and
later research on convolutional graph neural networks. In               link prediction tasks. With two nodes' hidden representa-
particular, the idea of message passing is inherited by spatial-        tions from GNNs as inputs, a similarity function or a neu-
based convolutional graph neural networks.                              ral network can be utilized to predict the label/connection
                                                                        strength of an edge.
Convolutional graph neural networks (ConvGNNs) gen-
eralize the operation of convolution from grid data to graph         · Graph-level outputs relate to the graph classification
data. The main idea is to generate a node v's representation by         task. To obtain a compact representation on the graph
aggregating its own features xv and neighbors' features xu,             level, GNNs are often combined with pooling and read-
where u  N (v). Different from RecGNNs, ConvGNNs stack                  out operations. Detailed information about pooling and
multiple graph convolutional layers to extract high-level node          readouts will be reviewed in Section V-C.
representations. ConvGNNs play a central role in building
up many other complex GNN models. Figure 2a shows a                  Training Frameworks. Many GNNs (e.g., ConvGNNs) can
ConvGNN for node classification. Figure 2b demonstrates a         be trained in a (semi-) supervised or purely unsupervised way
ConvGNN for graph classification.                                 within an end-to-end learning framework, depending on the
                                                                  learning tasks and label information available at hand.
Graph autoencoders (GAEs) are unsupervised learning
frameworks which encode nodes/graphs into a latent vector            · Semi-supervised learning for node-level classification.
space and reconstruct graph data from the encoded infor-                Given a single network with partial nodes being labeled
mation. GAEs are used to learn network embeddings and                   and others remaining unlabeled, ConvGNNs can learn a
graph generative distributions. For network embedding, GAEs             robust model that effectively identifies the class labels
learn latent node representations through reconstructing graph          for the unlabeled nodes [22]. To this end, an end-to-
structural information such as the graph adjacency matrix. For          end framework can be built by stacking a couple of
graph generation, some methods generate nodes and edges of              graph convolutional layers followed by a softmax layer
a graph step by step while other methods output a graph all             for multi-class classification.
at once. Figure 2c presents a GAE for network embedding.
                                                                     · Supervised learning for graph-level classification.
Spatial-temporal graph neural networks (STGNNs) aim                     Graph-level classification aims to predict the class label(s)
to learn hidden patterns from spatial-temporal graphs, which            for an entire graph [52], [54], [78], [79]. The end-
become increasingly important in a variety of applications such         to-end learning for this task can be realized with a
as traffic speed forecasting [72], driver maneuver anticipation         combination of graph convolutional layers, graph pooling
[73], and human action recognition [75]. The key idea of                layers, and/or readout layers. While graph convolutional
STGNNs is to consider spatial dependency and temporal                   layers are responsible for exacting high-level node rep-
dependency at the same time. Many current approaches in-                resentations, graph pooling layers play the role of down-
tegrate graph convolutions to capture spatial dependency with           sampling, which coarsens each graph into a sub-structure
RNNs or CNNs to model the temporal dependency. Figure 2d                each time. A readout layer collapses node representations
illustrates a STGNN for spatial-temporal graph forecasting.             of each graph into a graph representation. By applying
                                                                        a multi-layer perceptron and a softmax layer to graph
B. Frameworks                                                           representations, we can build an end-to-end framework
                                                                        for graph classification. An example is given in Fig 2b.
   With the graph structure and node content information as
inputs, the outputs of GNNs can focus on different graph             · Unsupervised learning for graph embedding. When
analytics tasks with one of the following mechanisms:                   no class labels are available in graphs, we can learn the
                                                                        graph embedding in a purely unsupervised way in an end-
   · Node-level outputs relate to node regression and node              to-end framework. These algorithms exploit edge-level
      classification tasks. RecGNNs and ConvGNNs can extract            information in two ways. One simple way is to adopt
      high-level node representations by information propa-             an autoencoder framework where the encoder employs
      gation/graph convolution. With a multi-perceptron or a            graph convolutional layers to embed the graph into the
      softmax layer as the output layer, GNNs are able to               latent representation upon which a decoder is used to
      perform node-level tasks in an end-to-end manner.                 reconstruct the graph structure [61], [62]. Another pop-

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                                 5

                                                                                 ular way is to utilize the negative sampling approach

                                                                                 which samples a portion of node pairs as negative pairs
                                                                                 while existing node pairs with links in the graphs are
                                                                                 positive pairs. Then a logistic regression layer is applied

                                                   

                      ...                ...                                     to distinguish between positive and negative pairs [42].

                                                                                 In Table III, we summarize the main characteristics of

                                                                                 representative RecGNNs and ConvGNNs. Input sources, pool-

                                                                                 ing layers, readout layers, and time complexity are compared

(a) A ConvGNN with multiple graph convolutional layers. A graph convo- among various models. In more detail, we only compare the
lutional layer encapsulates each node's hidden representation by aggregating
feature information from its neighbors. After feature aggregation, a non-linear  time complexity of the message passing/graph convolution

transformation is applied to the resulted outputs. By stacking multiple layers, operation in each model. As methods in [19] and [20] require

the final hidden representation of each node receives messages from a further eigenvalue decomposition, the time complexity is O(n3). The
neighborhood.
                                                                                 time complexity of [46] is also O(n3) due to the node pair-

                                                                                 wise shortest path computation. Other methods incur equiva-
                                                                                 lent time complexity, which is O(m) if the graph adjacency
                                                                                 matrix is sparse and is O(n2) otherwise. This is because in
                                                                                 these methods the computation of each node vi's representa-
                                                                                 tion involves its di neighbors, and the sum of di over all nodes

               ...                  ...

                                                                                 exactly equals the number of edges. The time complexity of

                                                                                 several methods are missing in Table III. These methods either

                                                                                 lack a time complexity analysis in their papers or report the

(b) A ConvGNN with pooling and readout layers for graph classification           time complexity of their overall models or algorithms.
[21]. A graph convolutional layer is followed by a pooling layer to coarsen
a graph into sub-graphs so that node representations on coarsened graphs                 IV. RECURRENT GRAPH NEURAL NETWORKS
represent higher graph-level representations. A readout layer summarizes the        Recurrent graph neural networks (RecGNNs) are mostly pi-
final graph representation by taking the sum/mean of hidden representations
of sub-graphs.

                                                                                 oneer works of GNNs. They apply the same set of parameters

                                                                                 recurrently over nodes in a graph to extract high-level node

                                                            )                    representations. Constrained by computational power, earlier

                                                                                 research mainly focused on directed acyclic graphs [13], [80].

                    ......                    (        )                         Graph Neural Network (GNN*2) proposed by Scarselli et

                                                                                 al. extends prior recurrent models to handle general types of

                                                                                 graphs, e.g., acyclic, cyclic, directed, and undirected graphs

                                                                                 [15]. Based on an information diffusion mechanism, GNN*

(c) A GAE for network embedding [61]. The encoder uses graph convolutional       updates nodes' states by exchanging neighborhood information
layers to get a network embedding for each node. The decoder computes the        recurrently until a stable equilibrium is reached. A node's
pair-wise distance given network embeddings. After applying a non-linear         hidden state is recurrently updated by
activation function, the decoder reconstructs the graph adjacency matrix. The
network is trained by minimizing the discrepancy between the real adjacency      h(vt) =          f (xv, xe(v,u), xu, hu(t-1)),  (1)
matrix and the reconstructed adjacency matrix.

                                                                                          uN (v)

                                                                where f (·) is a parametric function, and h(v0) is initialized

                                                                                 randomly. The sum operation enables GNN* to be applicable

                           ...           ...                                     to all nodes, even if the number of neighbors differs and no
                                                                                 neighborhood ordering is known. To ensure convergence, the

                                                                                 recurrent function f (·) must be a contraction mapping, which

                                                                                 shrinks the distance between two points after projecting them

(d) A STGNN for spatial-temporal graph forecasting [74]. A graph convolu-        into a latent space. In the case of f (·) being a neural network,
tional layer is followed by a 1D-CNN layer. The graph convolutional layer        a penalty term has to be imposed on the Jacobian matrix
operates on A and X(t) to capture the spatial dependency, while the 1D-CNN       of parameters. When a convergence criterion is satisfied,
layer slides over X along the time axis to capture the temporal dependency.      the last step node hidden states are forwarded to a readout
The output layer is a linear transformation, generating a prediction for each    layer. GNN* alternates the stage of node state propagation
node, such as its future value at the next time step.

Fig. 2: Different graph neural network models built with                         and the stage of parameter gradient computation to minimize
graph convolutional layers. The term Gconv denotes a graph                       a training objective. This strategy enables GNN* to handle
convolutional layer. The term MLP denotes a multi-layer                          cyclic graphs. In follow-up works, Graph Echo State Network
perceptron. The term CNN denotes a standard convolutional                        (GraphESN) [16] extends echo state networks to improve the

layer.                                                                              2As GNN is used to represent broad graph neural networks in the survey,
                                                                                 we name this particular method GNN* to avoid ambiguity.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                            6

TABLE III: Summary of RecGNNs and ConvGNNs. Missing values ("-") in pooling and readout layers indicate that the method
only experiments on node-level/edge-level tasks.

Approach                   Category                Inputs    Pooling                          Readout                Time Complexity

GNN* (2009) [15]           RecGNN                  A, X, Xe  -                                a dummy super node     O(m)
GraphESN (2010) [16]       RecGNN                  A, X      -                                mean                   O(m)
GGNN (2015) [17]           RecGNN                  A, X      -                                attention sum          O(m)
SSE (2018) [18]            RecGNN                  A, X      -                                -                      -
Spectral CNN (2014) [19]   Spectral-based ConvGNN  A, X      spectral clustering+max pooling  max                    O(n3)
Henaff et al. (2015) [20]  Spectral-based ConvGNN  A, X      spectral clustering+max pooling                         O(n3)
ChebNet (2016) [21]        Spectral-based ConvGNN  A, X      efficient pooling                sum                    O(m)
GCN (2017) [22]            Spectral-based ConvGNN  A, X      -                                -                      O(m)
CayleyNet (2017) [23]      Spectral-based ConvGNN  A, X      mean/graclus pooling             -                      O(m)
AGCN (2018) [40]           Spectral-based ConvGNN  A, X      max pooling                      sum                    O(n2)
DualGCN (2018) [41]        Spectral-based ConvGNN  A, X      -                                -                      O(m)
NN4G (2009) [24]           Spatial-based ConvGNN   A, X      -                                sum/mean               O(m)
DCNN (2016) [25]           Spatial-based ConvGNN   A, X      -                                mean                   O(n2)
PATCHY-SAN (2016) [26]     Spatial-based ConvGNN   A, X, Xe  -                                sum                    -
MPNN (2017) [27]           Spatial-based ConvGNN   A, X, Xe  -                                attention sum/set2set  O(m)
GraphSage (2017) [42]      Spatial-based ConvGNN   A, X      -                                -                      -
GAT (2017) [43]            Spatial-based ConvGNN   A, X      -                                -                      O(m)
MoNet (2017) [44]          Spatial-based ConvGNN   A, X      -                                -                      O(m)
LGCN (2018) [45]           Spatial-based ConvGNN   A, X      -                                -                      -
PGC-DGCNN (2018) [46]      Spatial-based ConvGNN   A, X      sort pooling                     attention sum          O(n3)
CGMM (2018) [47]           Spatial-based ConvGNN   A, X, Xe  -                                sum                    -
GAAN (2018) [48]           Spatial-based ConvGNN   A, X      -                                -                      O(m)
FastGCN (2018) [49]        Spatial-based ConvGNN   A, X      -                                -                      -
StoGCN (2018) [50]         Spatial-based ConvGNN   A, X      -                                -                      -
Huang et al. (2018) [51]   Spatial-based ConvGNN   A, X      -                                -                      -
DGCNN (2018) [52]          Spatial-based ConvGNN   A, X      sort pooling                     -                      O(m)
DiffPool (2018) [54]       Spatial-based ConvGNN   A, X      differential pooling             mean                   O(n2)
GeniePath (2019) [55]      Spatial-based ConvGNN   A, X      -                                -                      O(m)
DGI (2019) [56]            Spatial-based ConvGNN   A, X      -                                -                      O(m)
GIN (2019) [57]            Spatial-based ConvGNN   A, X      -                                sum                    O(m)
ClusterGCN (2019) [58]     Spatial-based ConvGNN   A, X      -                                -                      -

training efficiency of GNN*. GraphESN consists of an encoder        where hv(0) = xv. Different from GNN* and GraphESN,
and an output layer. The encoder is randomly initialized and        GGNN uses the back-propagation through time (BPTT) algo-
requires no training. It implements a contractive state transition  rithm to learn the model parameters. This can be problematic
function to recurrently update node states until the global         for large graphs, as GGNN needs to run the recurrent function
graph state reaches convergence. Afterward, the output layer        multiple times over all nodes, requiring the intermediate states
is trained by taking the fixed node states as inputs.               of all nodes to be stored in memory.

   Gated Graph Neural Network (GGNN) [17] employs a gated              Stochastic Steady-state Embedding (SSE) proposes a learn-
recurrent unit (GRU) [81] as a recurrent function, reducing the     ing algorithm that is more scalable to large graphs [18]. SSE
recurrence to a fixed number of steps. The advantage is that it     updates node hidden states recurrently in a stochastic and
no longer needs to constrain parameters to ensure convergence.      asynchronous fashion. It alternatively samples a batch of nodes
A node hidden state is updated by its previous hidden states        for state update and a batch of nodes for gradient computation.
and its neighboring hidden states, defined as                       To maintain stability, the recurrent function of SSE is defined
                                                                    as a weighted average of the historical states and new states,
          h(vt) = GRU (h(vt-1),          Whu(t-1)),          (2)    which takes the form

                                 uN (v)

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                                    7

                                 ()        ())                                  L = UUT , where U = [u0, u1, · · · , un-1]  Rn×n is
... ()      ()                                      Grec        ()
Grec                Grec                                                        the matrix of eigenvectors ordered by eigenvalues and  is

                                                                                the diagonal matrix of eigenvalues (spectrum), ii = i.

(a) Recurrent Graph Neural Networks (RecGNNs). RecGNNs use the same             The eigenvectors of the normalized Laplacian matrix form
graph recurrent layer (Grec) in updating node representations.                  an orthonormal space, in mathematical words UT U = I. In

                                                                                graph signal processing, a graph signal x  Rn is a feature

                                                                                vector of all nodes of a graph where xi is the value of the ith

... ()      ()                   ()        ()) Gconvk ()                        node. The graph Fourier transform to a signal x is defined

Gconv1              Gconv2                                                      as F (x) = UT x, and the inverse graph Fourier transform is

                                                                                defined as F -1(x^) = Ux^, where x^ represents the resulted

                                                                                signal from the graph Fourier transform. The graph Fourier

(b) Convolutional Graph Neural Networks (ConvGNNs). ConvGNNs use a              transform projects the input graph signal to the orthonormal
different graph convolutional layer (Gconv) in updating node representations.
                                                                                space where the basis is formed by eigenvectors of the nor-
                 Fig. 3: RecGNNs v.s. ConvGNNs
                                                                                malized graph Laplacian. Elements of the transformed signal

                                                                                x^ are the coordinates of the graph signal in the new space

                                                                                so that the input signal can be represented as x = i x^iui,
                                                                                which is exactly the inverse graph Fourier transform. Now the

hv(t) = (1 - )h(vt-1) + W1(W2[xv,                    [hu(t-1), xu]]),           graph convolution of the input signal x with a filter g  Rn

                                                                        uN (v)  is defined as

                                                                        (3)                    x G g = F -1(F (x) F (g))               (4)
where  is a hyper-parameter, and hv(0) is initialized randomly.                                         = U(UT x UT g),

While conceptually important, SSE does not theoretically                        where denotes the element-wise product. If we denote a
                                                                                filter as g = diag(UT g), then the spectral graph convolution
prove that the node states will gradually converge to fixed
                                                                                is simplified as
points by applying Equation 3 repeatedly.

     V. CONVOLUTIONAL GRAPH NEURAL NETWORKS                                                         x G g = UgUT x.                    (5)

   Convolutional graph neural networks (ConvGNNs) are                           Spectral-based ConvGNNs all follow this definition. The key
closely related to recurrent graph neural networks. Instead of
iterating node states with contractive constraints, ConvGNNs                    difference lies in the choice of the filter g.
address the cyclic mutual dependencies architecturally using a                     Spectral Convolutional Neural Network (Spectral CNN)
fixed number of layers with different weights in each layer.
This key distinction is illustrated in Figure 3. As graph                       [19] assumes the filter g = i(,kj) is a set of learnable
convolutions are more efficient and convenient to composite                     parameters and considers graph signals with multiple channels.
with other neural networks, the popularity of ConvGNNs
has been rapidly growing in recent years. ConvGNNs fall                         The graph convolutional layer of Spectral CNN is defined as
into two categories, spectral-based and spatial-based. Spectral-
based approaches define graph convolutions by introducing                       fk-1
filters from the perspective of graph signal processing [82]
where the graph convolutional operation is interpreted as                       H:(,kj) = (         U(i,kj)UT H:(,ki-1))  (j = 1, 2, · · · , fk), (6)
removing noises from graph signals. Spatial-based approaches
inherit ideas from RecGNNs to define graph convolutions by                                     i=1
information propagation. Since GCN [22] bridged the gap be-
tween spectral-based approaches and spatial-based approaches,                   where k is the layer index, H(k-1)  Rn×fk-1 is the input
spatial-based methods have developed rapidly recently due to                    graph signal, H(0) = X, fk-1 is the number of input channels
its attractive efficiency, flexibility, and generality.                         and fk is the number of output channels, (i,kj) is a diagonal
                                                                                matrix filled with learnable parameters. Due to the eigen-

                                                                                decomposition of the Laplacian matrix, Spectral CNN faces

                                                                                three limitations. First, any perturbation to a graph results in

                                                                                a change of eigenbasis. Second, the learned filters are domain

                                                                                dependent, meaning they cannot be applied to a graph with a
                                                                                different structure. Third, eigen-decomposition requires O(n3)

                                                                                computational complexity. In follow-up works, ChebNet [21]

                                                                                and GCN [22] reduce the computational complexity to O(m)

A. Spectral-based ConvGNNs                                                      by making several approximations and simplifications.

Background Spectral-based methods have a solid math-                            Chebyshev Spectral CNN (ChebNet) [21] approximates the

                                                                                filter g by Chebyshev polynomials of the diagonal matrix of
ematical foundation in graph signal processing [82], [83],                                             K    iTi(~ ),             ~
                                                                                eigenvalues, i.e, g =  i=0                where     =  2/max  -

[84]. They assume graphs to be undirected. The normalized                       In, and the values of ~ lie in [-1, 1]. The Chebyshev polyno-

graph Laplacian matrix is a mathematical representation of an                   mials are defined recursively by Ti(x) = 2xTi-1(x)-Ti-2(x)

undirected  graph,  defined  as  L  =  In  -  D-  1  AD-  1  ,  where           with T0(x) = 1 and T1(x) = x. As a result, the convolution
                                                  2       2

D is a diagonal matrix of node degrees, Dii = j(Ai,j).                          of a graph signal x with the defined filter g is
The normalized graph Laplacian matrix possesses the prop-
                                                                                                            K
erty of being real symmetric positive semidefinite. With this
                                                                                               x G g = U( iTi(~ ))UT x,                (7)
property, the normalized Laplacian matrix can be factored as
                                                                                                            i=0

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                                                   8

where L~ = 2L/max - In. As Ti(L~) = UTi(~ )UT , which                                      these two layers share parameters, they use the normalized
can be proven by induction on i, ChebNet takes the form,                                   adjacency matrix A¯ and the positive pointwise mutual in-

                                         K                                                 formation (PPMI) matrix which captures nodes co-occurrence

                          x G g = iTi(L~)x,                                           (8)  information through random walks sampled from a graph. The

                                         i=0                                               PPMI matrix is defined as

As an improvement over Spectral CNN, the filters defined                                   PPMIv1,v2  =  max(log( count(v1, v2) · |D| ), 0),                 (14)
by ChebNet are localized in space, which means filters can                                                           count(v1)count(v2)
extract local features independently of the graph size. The
spectrum of ChebNet is mapped to [-1, 1] linearly. CayleyNet                               where v1, v2  V , |D| = v1,v2 count(v1, v2) and the
[23] further applies Cayley polynomials which are parametric                               count(·) function returns the frequency that node v and/or
rational complex functions to capture narrow frequency bands.                              node u co-occur/occur in sampled random walks. By ensem-
The spectral graph convolution of CayleyNet is defined as
                                                                                           bling outputs from dual graph convolutional layers, DGCN
                                              r
                                                                                           encodes both local and global structural information without
   x G g = c0x + 2Re{ cj(hL - iI)j(hL + iI)-jx}, (9)
                                                                                           the need to stack multiple graph convolutional layers.
                                            j=1
                                                                                           B. Spatial-based ConvGNNs

where Re(·) returns the real part of a complex number, c0 is                                  Analogous to the convolutional operation of a conventional
a real coefficent, cj is a complex coefficent, i is the imaginary                          CNN on an image, spatial-based methods define graph convo-
number, and h is a parameter which controls the spectrum of                                lutions based on a node's spatial relations. Images can be con-
a Cayley filter. While preserving spatial locality, CayleyNet                              sidered as a special form of graph with each pixel representing
shows that ChebNet can be considered as a special case of                                  a node. Each pixel is directly connected to its nearby pixels,
CayleyNet.                                                                                 as illustrated in Figure 1a. A filter is applied to a 3 × 3 patch
                                                                                           by taking the weighted average of pixel values of the central
   Graph Convolutional Network (GCN) [22] introduces a                                     node and its neighbors across each channel. Similarly, the
first-order approximation of ChebNet. Assuming K = 1 and                                   spatial-based graph convolutions convolve the central node's
max = 2 , Equation 8 is simplified as                                                      representation with its neighbors' representations to derive the
                                                                                           updated representation for the central node, as illustrated in
                   x  G     g  =   0x    -  1     D-     1  AD-    1  x.           (10)    Figure 1b. From another perspective, spatial-based ConvGNNs
                                                         2         2                       share the same idea of information propagation/message pass-
                                                                                           ing with RecGNNs. The spatial graph convolutional operation
To restrain the number of parameters and avoid over-fitting,                               essentially propagates node information along edges.
GCN further assume  = 0 = -1, leading to the following
definition of a graph convolution,                                                            Neural Network for Graphs (NN4G) [24], proposed in
                                                                                           parallel with GNN*, is the first work towards spatial-based
                   x  G     g  =   (In   +     D-     1  AD-    1  )x.             (11)    ConvGNNs. Distinctively different from RecGNNs, NN4G
                                                      2         2                          learns graph mutual dependency through a compositional
                                                                                           neural architecture with independent parameters at each layer.
To allow multi-channels of inputs and outputs, GCN modifies                                The neighborhood of a node can be extended through in-
Equation 11 into a compositional layer, defined as                                         cremental construction of the architecture. NN4G performs
                                                                                           graph convolutions by summing up a node's neighborhood
                      H = X G g = f (A¯ X),                                        (12)    information directly. It also applies residual connections and
                                                                                           skip connections to memorize information over each layer. As
where  A¯       =  In     +  D-      1  AD-    1  and       f (·)  is     an  activation   a result, NN4G derives its next layer node states by
                                     2         2

function.  Using      In  +D-     1  AD-    1     empirically      causes     numerical
                                  2         2

instability to GCN. To address this problem, GCN applies

a   normalization     trick    to    replace      A¯  =     In  +  D-     1   AD-  1  by
                                                                          2        2

A¯  =  D~ -  1  A~ D~ -  1  with     A~  =  A + In          and    D~ ii  =   j A~ ij .
             2           2

Being a spectral-based method, GCN can be also interpreted                                                                         k-1

as a spatial-based method. From a spatial-based perspective,                               h(vk) = f (W(k)T xv +                             (k)T h(uk-1)),  (15)

GCN can be considered as aggregating feature information                                                               i=1 uN (v)

from a node's neighborhood. Equation 12 can be expressed as                                where f (·) is an activation function and hv(0) = 0. Equation
                                                                                           15 can also be written in a matrix form:
       hv = f (T (                                A¯v,uxu)) v  V. (13)

                               u{N (v)v}                                                                                                k-1

   Several recent works made incremental improvements over                                 H(k) = f (XW(k) + AH(k-1)(k)),                                    (16)
GCN [22] by exploring alternative symmetric matrices. Adap-
tive Graph Convolutional Network (AGCN) [40] learns hid-                                                                                i=1
den structural relations unspecified by the graph adjacency
matrix. It constructs a so-called residual graph adjacency                                 which resembles the form of GCN [22]. One difference is
matrix through a learnable distance function which takes two
nodes' features as inputs. Dual Graph Convolutional Network                                that NN4G uses the unnormalized adjacency matrix which
(DGCN) [41] introduces a dual graph convolutional architec-
ture with two graph convolutional layers in parallel. While                                may potentially cause hidden node states to have extremely

                                                                                           different scales. Contextual Graph Markov Model (CGMM)

                                                                                           [47] proposes a probabilistic model inspired by NN4G. While

                                                                                           maintaining spatial locality, CGMM has the benefit of proba-

                                                                                           bilistic interpretability.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                               9

   Diffusion Convolutional Neural Network (DCNN) [25] re-                                                                     
gards graph convolutions as a diffusion process. It assumes                                                           
information is transferred from one node to one of its neigh-
boring nodes with a certain transition probability so that                                    +                              +  +
information distribution can reach equilibrium after several                         + +                                   +
rounds. DCNN defines the diffusion graph convolution as

                    H(k) = f (W(k) PkX),                                    (17)                                                 
                                                                                                                                
where f (·) is an activation function and the probability tran-
sition matrix P  Rn×n is computed by P = D-1A. Note                                                                             
that in DCNN, the hidden representation matrix H(k) remains
the same dimension as the input feature matrix X and is                           (a) GCN [22] explicitly assigns     (b) GAT [43] implicitly captures
not a function of its previous hidden representation matrix                                                           the weight aij via an end-to-end
H(k-1). DCNN concatenates H(1), H(2), · · · , H(K) together                       a non-parametric weight aij =       neural network architecture, so
as the final model outputs. As the stationary distribution                                  1                         that more important nodes receive
of a diffusion process is a summation of power series of                                             to the neighbor  larger weights.
probability transition matrices, Diffusion Graph Convolution                        deg(vi)deg(vj )
(DGC) [72] sums up outputs at each diffusion step instead of
concatenation. It defines the diffusion graph convolution by                      vj of vi during the aggregation

                                                                                  process.

                                                                                    Fig. 4: Differences between GCN [22] and GAT [43]

                     K                                                            where hv(0) = xv, Uk(·) and Mk(·) are functions with
                                                                                  learnable parameters. After deriving the hidden representations
                    H = f (PkXW(k)),                                        (18)  of each node, h(vK) can be passed to an output layer to perform
                                                                                  node-level prediction tasks or to a readout function to perform
                     k=0                                                          graph-level prediction tasks. The readout function generates
                                                                                  a representation of the entire graph based on node hidden
where W(k)  RD×F and f (·) is an activation function.                             representations. It is generally defined as

Using the power of a transition probability matrix implies that                                      hG = R(hv(K)|v  G),                 (22)

distant neighbors contribute very little information to a central                 where R(·) represents the readout function with learnable pa-
                                                                                  rameters. MPNN can cover many existing GNNs by assuming
node. PGC-DGCNN [46] increases the contributions of distant                       different forms of Uk(·), Mk(·), and R(·), such as [22], [85],
                                                                                  [86], [87]. However, Graph Isomorphism Network (GIN) [57]
neighbors based on shortest paths. It defines a shortest path                     finds that previous MPNN-based methods are incapable of
adjacency matrix S(j). If the shortest path from a node v to                      distinguishing different graph structures based on the graph
a node u is of length j, then S(vj,u) = 1 otherwise 0. With                       embedding they produced. To amend this drawback, GIN
a hyperparameter r to control the receptive field size, PGC-                      adjusts the weight of the central node by a learnable parameter
                                                                                   (k). It performs graph convolutions by
DGCNN introduces a graph convolutional operation as follows

H(k)        =  r     f ((D~ (j))-1S(j)H(k-1)W(j,k)),                        (19)
               j=0

where D~ i(ij) = l Si(,jl), H(0) = X, and represents the                            h(vk) = M LP ((1 + (k))hv(k-1) +          h(uk-1)),  (23)
concatenation of vectors. The calculation of the shortest path
adjacency matrix can be expensive with O(n3) at maximum.                                                              uN (v)
Partition Graph Convolution (PGC) [75] partitions a node's
neighbors into Q groups based on certain criteria not limited to                  where M LP (·) represents a multi-layer perceptron.
shortest paths. PGC constructs Q adjacency matrices according                        As the number of neighbors of a node can vary from one to
to the defined neighborhood by each group. Then, PGC applies
GCN [22] with a different parameter matrix to each neighbor                       a thousand or even more, it is inefficient to take the full size
group and sums the results:                                                       of a node's neighborhood. GraphSage [42] adopts sampling to
                                                                                  obtain a fixed number of neighbors for each node. It performs
                     Q                                                            graph convolutions by

            H(k) =             A¯ (j)H(k-1)W(j,k),                          (20)

                     j=1

where H(0)  =       X, A¯ (j)  =  (~D(j)  )-  1  A~ (j  )  (~D(j  )  )-  1  and
                                              2                          2

A~ (j) = A(j) + I.                                                                  h(vk) = (W(k) · fk(h(vk-1), {h(uk-1), u  SN (v)})), (24)

Message Passing Neural Network (MPNN) [27] outlines                               where hv(0) = xv, fk(·) is an aggregation function, SN (v) is a
                                                                                  random sample of the node v's neighbors. The aggregation
a general framework of spatial-based ConvGNNs. It treats                          function should be invariant to the permutations of node
                                                                                  orderings such as a mean, sum or max function.
graph convolutions as a message passing process in which
                                                                                     Graph Attention Network (GAT) [43] assumes contributions
information can be passed from one node to another along                          of neighboring nodes to the central node are neither identical
                                                                                  like GraphSage [42], nor pre-determined like GCN [22] (this
edges directly. MPNN runs K-step message passing iterations                       difference is illustrated in Figure 4). GAT adopts attention

to let information propagate further. The message passing

function (namely the spatial graph convolution) is defined as

hv(k) = Uk(h(vk-1),            Mk(hv(k-1), h(uk-1), xevu)), (21)

                     uN (v)

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019        10

mechanisms to learn the relative weights between two con-         node, LGCN assembles a feature matrix which consists of its
nected nodes. The graph convolutional operation according to      neighborhood and sorts this feature matrix along each column.
GAT is defined as,                                                The first q rows of the sorted feature matrix are taken as the
                                                                  input data for the central node.
h(vk) = (           v(ku)W(k)h(uk-1)),                      (25)
                                                                  Improvement in terms of training efficiency Training Con-
           uN (v)v                                                vGNNs such as GCN [22] usually is required to save the whole
                                                                  graph data and intermediate states of all nodes into memory.
where hv(0) = xv. The attention weight v(ku) measures the         The full-batch training algorithm for ConvGNNs suffers sig-
connective strength between the node v and its neighbor u:        nificantly from the memory overflow problem, especially when
                                                                  a graph contains millions of nodes. To save memory, Graph-
v(ku) = sof tmax(g(aT [W(k)h(vk-1)||W(k)h(uk-1))), (26)           Sage [42] proposes a batch-training algorithm for ConvGNNs.
                                                                  It samples a tree rooted at each node by recursively expanding
where g(·) is a LeakyReLU activation function and a is a          the root node's neighborhood by K steps with a fixed sample
vector of learnable parameters. The softmax function ensures      size. For each sampled tree, GraphSage computes the root
that the attention weights sum up to one over all neighbors of    node's hidden representation by hierarchically aggregating
the node v. GAT further performs the multi-head attention to      hidden node representations from bottom to top.
increase the model's expressive capability. This shows an im-
pressive improvement over GraphSage on node classification           Fast Learning with Graph Convolutional Network (Fast-
tasks. While GAT assumes the contributions of attention heads     GCN) [49] samples a fixed number of nodes for each graph
are equal, Gated Attention Network (GAAN) [48] introduces a       convolutional layer instead of sampling a fixed number of
self-attention mechanism which computes an additional atten-      neighbors for each node like GraphSage [42]. It interprets
tion score for each attention head. Apart from applying graph     graph convolutions as integral transforms of embedding func-
attention spatially, GeniePath [55] further proposes an LSTM-     tions of nodes under probability measures. Monte Carlo ap-
like gating mechanism to control information flow across          proximation and variance reduction techniques are employed
graph convolutional layers. There are other graph attention       to facilitate the training process. As FastGCN samples nodes
models which might be of interest [88], [89]. However, they       independently for each layer, between-layers connections are
do not belong to the ConvGNN framework.                           potentially sparse. Huang et al. [51] propose an adaptive
                                                                  layer-wise sampling approach where node sampling for the
   Mixture Model Network (MoNet) [44] adopts a different          lower layer is conditioned on the top one. This method
approach to assign different weights to a node's neighbors. It    achieves higher accuracy compared to FastGCN at the cost
introduces node pseudo-coordinates to determine the relative      of employing a much more complicated sampling scheme.
position between a node and its neighbor. Once the relative
position between two nodes is known, a weight function maps          In another work, Stochastic Training of Graph Convolu-
the relative position to the relative weight between these two    tional Networks (StoGCN) [50] reduces the receptive field
nodes. In such a way, the parameters of a graph filter can be     size of a graph convolution to an arbitrarily small scale using
shared across different locations. Under the MoNet framework,     historical node representations as a control variate. StoGCN
several existing approaches for manifolds such as Geodesic        achieves comparable performance even with two neighbors per
CNN (GCNN) [90], Anisotropic CNN (ACNN) [91], Spline              node. However, StoGCN still has to save intermediate states
CNN [92], and for graphs such as GCN [22], DCNN [25] can          of all nodes, which is memory-consuming for large graphs.
be generalized as special instances of MoNet by constructing
nonparametric weight functions. MoNet additionally proposes          Cluster-GCN [58] samples a subgraph using a graph cluster-
a Gaussian kernel with learnable parameters to learn the          ing algorithm and performs graph convolutions to nodes within
weight function adaptively.                                       the sampled subgraph. As the neighborhood search is also re-
                                                                  stricted within the sampled subgraph, Cluster-GCN is capable
   Another distinct line of works achieve weight sharing across   of handling larger graphs and using deeper architectures at
different locations by ranking a node's neighbors based on        the same time, in less time and with less memory. Cluster-
certain criteria and associating each ranking with a learnable    GCN notably provides a straightforward comparison of time
weight. PATCHY-SAN [26] orders neighbors of each node             complexity and memory complexity for existing ConvGNN
according to their graph labelings and selects the top q          training algorithms. We analyze its results based on Table IV.
neighbors. Graph labelings are essentially node scores which
can be derived by node degree, centrality, and Weisfeiler-           In Table IV, GCN [22] is the baseline method which
Lehman color [93], [94]. As each node now has a fixed             conducts the full-batch training. GraphSage saves memory at
number of ordered neighbors, graph-structured data can be         the cost of sacrificing time efficiency. Meanwhile, the time
converted into grid-structured data. PATCHY-SAN applies a         and memory complexity of GraphSage grows exponentially
standard 1D convolutional filter to aggregate neighborhood        with an increase of K and r. The time complexity of Sto-
feature information where the order of the filter's weights       GCN is the highest, and the bottleneck of the memory remains
corresponds to the order of a node's neighbors. The ranking       unsolved. However, Sto-GCN can achieve satisfactory perfor-
criterion of PATCHY-SAN only considers graph structures,          mance with very small r. The time complexity of Cluster-GCN
which requires heavy computation for data processing. Large-      remains the same as the baseline method since it does not
scale Graph Convolutional Network (LGCN) [45] ranks a             introduce redundant computations. Of all the methods, Cluster-
node's neighbors based on node feature information. For each      GCN realizes the lowest memory complexity.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                11

TABLE IV: Time and memory complexity comparison for ConvGNN training algorithms (summarized by [58]). n is the total
number of nodes. m is the total number of edges. K is the number of layers. s is the batch size. r is the number of neighbors
being sampled for each node. For simplicity, the dimensions of the node hidden features remain constant, denoted by d.

Complexity  GCN [22]       GraphSage [42]                   FastGCN [49]   StoGCN [50]             Cluster-GCN [58]

Time        O(Kmd + Knd2)  O(rK nd2)                        O(K rnd2 )     O(Kmd + Knd2 + rK nd2)  O(Kmd + Knd2)
Memory      O(Knd + Kd2)   O(srK d + Kd2)                   O(Ksrd + Kd2)  O(Knd + Kd2)            O(Ksd + Kd2)

Comparison between spectral and spatial models Spectral            the mean/max/sum value in the pooling window is fast:
models have a theoretical foundation in graph signal process-
ing. By designing new graph signal filters (e.g., Cayleynets       hG = mean/max/sum(h(1K), h(2K), ..., h(nK)),           (27)
[23]), one can build new ConvGNNs. However, spatial models
are preferred over spectral models due to efficiency, generality,  where K is the index of the last graph convolutional layer.
and flexibility issues. First, spectral models are less efficient
than spatial models. Spectral models either need to perform           Henaff et al. [20] show that performing a simple max/mean
eigenvector computation or handle the whole graph at the           pooling at the beginning of the network is especially important
same time. Spatial models are more scalable to large graphs        to reduce the dimensionality in the graph domain and mitigate
as they directly perform convolutions in the graph domain via      the cost of the expensive graph Fourier transform operation.
information propagation. The computation can be performed in       Furthermore, some works [17], [27], [46] also use attention
a batch of nodes instead of the whole graph. Second, spectral      mechanisms to enhance the mean/sum pooling.
models which rely on a graph Fourier basis generalize poorly
to new graphs. They assume a fixed graph. Any perturbations           Even with attention mechanisms, the reduction operation
to a graph would result in a change of eigenbasis. Spatial-        (such as sum pooling) is not satisfactory since it makes the
based models, on the other hand, perform graph convolutions        embedding inefficient: a fixed-size embedding is generated
locally on each node where weights can be easily shared across     regardless of the graph size. Vinyals et al. [101] propose the
different locations and structures. Third, spectral-based models   Set2Set method to generate a memory that increases with the
are limited to operate on undirected graphs. Spatial-based         size of the input. It then implements an LSTM that intends
models are more flexible to handle multi-source graph inputs       to integrate order-dependent information into the memory
such as edge inputs [15], [27], [86], [95], [96], directed graphs  embedding before a reduction is applied that would otherwise
[25], [72], signed graphs [97], and heterogeneous graphs [98],     destroy that information.
[99], because these graph inputs can be incorporated into the
aggregation function easily.                                          Defferrard et al. [21] address this issue in another way by
                                                                   rearranging nodes of a graph in a meaningful way. They devise
C. Graph Pooling Modules                                           an efficient pooling strategy in their approach ChebNet. Input
                                                                   graphs are first coarsened into multiple levels by the Graclus
   After a GNN generates node features, we can use them            algorithm [100]. After coarsening, the nodes of the input graph
for the final task. But using all these features directly can be   and its coarsened version are rearranged into a balanced binary
computationally challenging, thus, a down-sampling strategy        tree. Arbitrarily aggregating the balanced binary tree from
is needed. Depending on the objective and the role it plays        bottom to top will arrange similar nodes together. Pooling such
in the network, different names are given to this strategy: (1)    a rearranged signal is much more efficient than pooling the
the pooling operation aims to reduce the size of parameters        original.
by down-sampling the nodes to generate smaller representa-
tions and thus avoid overfitting, permutation invariance, and         Zhang et al. [52] propose the DGCNN with a similar pool-
computational complexity issues; (2) the readout operation is      ing strategy named SortPooling which performs pooling by
mainly used to generate graph-level representation based on        rearranging nodes to a meaningful order. Different from Cheb-
node representations. Their mechanism is very similar. In this     Net [21], DGCNN sorts nodes according to their structural
chapter, we use pooling to refer to all kinds of down-sampling     roles within the graph. The graph's unordered node features
strategies applied to GNNs.                                        from spatial graph convolutions are treated as continuous WL
                                                                   colors [93], and they are then used to sort nodes. In addition
   In some earlier works, the graph coarsening algorithms use      to sorting the node features, it unifies the graph size to q by
eigen-decomposition to coarsen graphs based on their topo-         truncating/extending the node feature matrix. The last n - q
logical structure. However, these methods suffer from the time     rows are deleted if n > q, otherwise q-n zero rows are added.
complexity issue. The Graclus algorithm [100] is an alternative
of eigen-decomposition to calculate a clustering version of           The aforementioned pooling methods mainly consider graph
the original graph. Some recent works [23] employed it as a        features and ignore the structural information of graphs. Re-
pooling operation to coarsen graphs.                               cently, a differentiable pooling (DiffPool) [54] is proposed,
                                                                   which can generate hierarchical representations of graphs.
   Nowadays, mean/max/sum pooling is the most primitive and        Compared to all previous coarsening methods, DiffPool does
effective way to implement down-sampling since calculating         not simply cluster the nodes in a graph but learns a cluster as-
                                                                   signment matrix S at layer k referred to as S(k)  Rnk×nk+1 ,
                                                                   where nk is the number of nodes at the kth layer. The
                                                                   probability values in matrix S(k) are being generated based

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                              12

on node features and topological structure using                  permutation matrix that changes the order of nodes. A GNN is
                                                                  equivariant if it satisfies f (QAQT , QX) = Qf (A, X). For
S(k) = sof tmax(ConvGN Nk(A(k), H(k))).                     (28)  graph-level tasks, let f (A, X)  Rd. A GNN is invariant if
                                                                  it satisfies f (QAQT , QX) = f (A, X). In order to achieve
The core idea of this is to learn comprehensive node assign-      equivariance or invariance, components of a GNN must be
ments which consider both topological and feature information     invariant to node orderings. Maron et al. [104] theoretically
of a graph, so Equation 28 can be implemented with any            study the characteristics of permutation invariant and equiv-
standard ConvGNNs. However, the drawback of DiffPool is           ariant linear layers for graph data.
that it generates dense graphs after pooling and thereafter the
computational complexity becomes O(n2).                           Universal approximation It is well known that multi-
                                                                  perceptron feedforward neural networks with one hidden layer
   Most recently, the SAGPool [102] approach is proposed,         can approximate any Borel measurable functions [105]. The
which considers both node features and graph topology and         universal approximation capability of GNNs has seldom been
learns the pooling in a self-attention manner.                    studied. Hammer et al. [106] prove that cascade correlation
                                                                  can approximate functions with structured outputs. Scarselli
   Overall, pooling is an essential operation to reduce graph     et al. [107] prove that a RecGNN [15] can approximate any
size. How to improve the effectiveness and computational          function that preserves unfolding equivalence up to any degree
complexity of pooling is an open question for investigation.      of precision. Two nodes are unfolding equivalent if their
                                                                  unfolding trees are identical where the unfolding tree of a node
D. Discussion of Theoretical Aspects                              is constructed by iteratively extending a node's neighborhood
                                                                  at a certain depth. Xu et al. [57] show that ConvGNNs under
   We discuss the theoretical foundation of graph neural net-     the framework of message passing [27] are not universal
works from different perspectives.                                approximators of continuous functions defined on multisets.
                                                                  Maron et al. [104] prove that an invariant graph network can
Shape of receptive field The receptive field of a node is the     approximate an arbitrary invariant function defined on graphs.
set of nodes that contribute to the determination of its final
node representation. When compositing multiple spatial graph                         VI. GRAPH AUTOENCODERS
convolutional layers, the receptive field of a node grows one
step ahead towards its distant neighbors each time. Micheli          Graph autoencoders (GAEs) are deep neural architectures
[24] prove that a finite number of spatial graph convolutional    which map nodes into a latent feature space and decode graph
layers exists such that for each node v  V the receptive          information from latent representations. GAEs can be used to
field of node v covers all nodes in the graph. As a result, a     learn network embeddings or generate new graphs. The main
ConvGNN is able to extract global information by stacking         characteristics of selected GAEs are summarized in Table V.
local graph convolutional layers.                                 In the following, we provide a brief review of GAEs from two
                                                                  perspectives, network embedding and graph generation.
VC dimension The VC dimension is a measure of model
complexity defined as the largest number of points that can       A. Network Embedding
be shattered by a model. There are few works on analyzing
the VC dimension of GNNs. Given the number of model                  A network embedding is a low-dimensional vector rep-
parameter p and the number of nodes n, Scarselli et al. [103]     resentation of a node which preserves a node's topological
derive that the VC dimension of a GNN* [15] is O(p4n2)            information. GAEs learn network embeddings using an en-
if it uses the sigmoid or tangent hyperbolic activation and is    coder to extract network embeddings and using a decoder to
O(p2n) if it uses the piecewise polynomial activation function.   enforce network embeddings to preserve the graph topological
This result suggests that the model complexity of a GNN*          information such as the PPMI matrix and the adjacency matrix.
[15] increases rapidly with p and n if the sigmoid or tangent
hyperbolic activation is used.                                       Earlier approaches mainly employ multi-layer perceptrons
                                                                  to build GAEs for network embedding learning. Deep Neural
Graph isomorphism Two graphs are isomorphic if they are           Network for Graph Representations (DNGR) [59] uses a
topologically identical. Given two non-isomorphic graphs G1       stacked denoising autoencoder [108] to encode and decode
and G2, Xu et al. [57] prove that if a GNN maps G1 and G2         the PPMI matrix via multi-layer perceptrons. Concurrently,
to different embeddings, these two graphs can be identified       Structural Deep Network Embedding (SDNE) [60] uses a
as non-isomorphic by the Weisfeiler-Lehman (WL) test of           stacked autoencoder to preserve the node first-order proximity
isomorphism [93]. They show that common GNNs such as              and second-order proximity jointly. SDNE proposes two loss
GCN [22] and GraphSage [42] are incapable of distinguishing       functions on the outputs of the encoder and the outputs
different graph structures. Xu et al. [57] further prove if the   of the decoder separately. The first loss function enables
aggregation functions and the readout functions of a GNN are      the learned network embeddings to preserve the node first-
injective, the GNN is at most as powerful as the WL test in       order proximity by minimizing the distance between a node's
distinguishing different graphs.                                  network embedding and its neighbors' network embeddings.
                                                                  The first loss function L1st is defined as
Equivariance and invariance A GNN must be an equivariant
function when performing node-level tasks and must be an          L1st =                Av,u||enc(xv) - enc(xu)||2, (29)
invariant function when performing graph-level tasks. For
node-level tasks, let f (A, X)  Rn×d be a GNN and Q be any                (v,u)E

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                                             13

                                TABLE V: Main characteristics of selected GAEs

Approaches            Inputs    Encoder                     Decoder                        Objective
DNGR (2016) [59]      A         a multi-layer perceptron    a multi-layer perceptron       reconstruct the PPMI matrix
SDNE (2016) [60]      A         a multi-layer perceptron    a multi-layer perceptron       preserve node 1st-order and 2nd-order proximity
GAE* (2016) [61]      A, X      a ConvGNN                   a similarity measure           reconstruct the adjacency matrix
VGAE (2016) [61]      A, X      a ConvGNN                   a similarity measure           learn the generative distribution of data
ARVGA (2018) [62]     A, X      a ConvGNN                   a similarity measure           learn the generative distribution of data adversarially
DNRE (2018) [63]      A         an LSTM network             an identity function           recover network embedding
NetRA (2018) [64]     A         an LSTM network             an LSTM network                recover network embedding with adversarial training
DeepGMG (2018) [65]   A, X, Xe  a RecGNN                    a decision process             maximize the expected joint log-likelihood
GraphRNN (2018) [66]  A         a RNN                       a decision process             maximize the likelihood of permutations
GraphVAE (2018) [67]  A, X, Xe  a ConvGNN                   a multi-layer perceptron       optimize the reconstruction loss
RGVAE (2018) [68]     A, X, Xe  a CNN                       a deconvolutional net          optimize the reconstruction loss with validity constraints
MolGAN (2018) [69]    A, X, Xe  a ConvGNN                   a multi-layer perceptron       optimize the generative adversarial loss and the RL loss
NetGAN (2018) [70]    A         an LSTM network             an LSTM network                optimize the generative adversarial loss

where xv = Av,: and enc(·) is an encoder which consists                      of GAE to learn the distribution of data. VGAE optimizes the
of a multi-layer perceptron. The second loss function enables                variational lower bound L:
the learned network embeddings to preserve the node second-
order proximity by minimizing the distance between a node's                  L = Eq(Z|X,A)[log p(A|Z)] - KL[q(Z|X, A)||p(Z)], (33)
inputs and its reconstructed inputs. Concretely, the second loss
function L2nd is defined as                                                  where KL(·) is the Kullback-Leibler divergence function

          L2nd = ||(dec(enc(xv)) - xv) bv||2, (30)                           which measures the distance between two distributions, p(Z)

                              vV                                             is a Gaussian prior p(Z) =  n    p(zi)  =  n    N  (zi  |0,  I),
                                                                                                         i=1            i=1
where bv,u = 1 if Av,u = 0, bv,u =  > 1 if Av,u = 1, and                                                          (zTi zj), q(Z|X, A) =
dec(·) is a decoder which consists of a multi-layer perceptron.              p(Aij = 1|zi, zj) = dec(zi, zj) =    = N (zi|µi, diag(i2)).
                                                                             n
   DNGR [59] and SDNE [60] only consider node structural                     i=1  q(zi|X,  A)  with   q(zi|X, A)
information which is about the connectivity between pairs of
nodes. They ignore nodes may contain feature information that                The mean vector µi is the ith row of an encoder's outputs
depicts the attributes of nodes themselves. Graph Autoencoder
(GAE*3) [61] leverages GCN [22] to encode node structural                    defined by Equation 31 and log i is derived similarly as
information and node feature information at the same time.
The encoder of GAE* consists of two graph convolutional                      µi with another encoder. According to Equation 33, VGAE
layers, which takes the form
                                                                             assumes the empirical distribution q(Z|X, A) should be as

                                                                             close as possible to the prior distribution p(Z). To further

                                                                             enforce the empirical distribution q(Z|X, A) approximate the

                                                                             prior distribution p(Z), Adversarially Regularized Variational

                                                                             Graph Autoencoder (ARVGA) [62], [109] employs the training

                                                                             scheme of a generative adversarial networks (GAN) [110]. A

                                                                             GAN plays a competition game between a generator and a

    Z = enc(X, A) = Gconv(f (Gconv(A, X; 1)); 2),                            discriminator in training generative models. A generator tries
                                                                       (31)
                                                                             to generate `fake samples' to be as real as possible while a
where Z denotes the network embedding matrix of a graph,
f (·) is a ReLU activation function and the Gconv(·) function                discriminator attempts to distinguish the `fake samples' from
is a graph convolutional layer defined by Equation 12. The
decoder of GAE* aims to decode node relational information                   real ones. Inspired by GANs, ARVGA endeavors to learn an
from their embeddings by reconstructing the graph adjacency
matrix, which is defined as                                                  encoder that produces an empirical distribution q(Z|X, A)

                                                                             which is indistinguishable from the prior distribution p(Z).

                                                                             Similar as GAE*, GraphSage [42] encodes node features

                                                                             with two graph convolutional layers. Instead of optimizing

A^ v,u = dec(zv, zu) = (zTv zu),                                             the reconstruction error, GraphSage shows that the relational

                                                            (32)             information between two nodes can be preserved by negative

where zv is the embedding of node v. GAE* is trained by                      sampling with the loss:
minimizing the negative cross entropy given the real adjacency
matrix A and the reconstructed adjacency matrix A^ .                         L(zv) = -log(dec(zv, zu))-QEvnPn(v) log(-dec(zv, zvn )),
                                                                                                                                                    (34)
   Simply reconstructing the graph adjacency matrix may lead
to overfitting due to the capacity of the autoencoders. Varia-               where node u is a neighbor of node v, node vn is a distant node
tional Graph Autoencoder (VGAE) [61] is a variational version                to node v and is sampled from a negative sampling distribution
                                                                             Pn(v), and Q is the number of negative samples. This loss
3We name it GAE* to avoid ambiguity in the survey.                           function essentially enforces close nodes to have similar repre-
                                                                             sentations and distant nodes to have dissimilar representations.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                        14

DGI [56] alternatively drives local network embeddings to         While these methods are domain-specific, alternative solutions
capture global structural information by maximizing local         are applicable to general graphs by means of iteratively adding
mutual information. It shows a distinct improvement over          nodes and edges to a growing graph until a certain criterion is
GraphSage [42] experimentally.                                    satisfied. Deep Generative Model of Graphs (DeepGMG) [65]
                                                                  assumes the probability of a graph is the sum over all possible
   For the aforementioned methods, they essentially learn         node permutations:
network embeddings by solving a link prediction problem.
However, the sparsity of a graph causes the number of             p(G) = p(G, ),  (37)
positive node pairs to be far less than the number of negative
node pairs. To alleviate the data sparsity problem in learning    
network embedding, another line of works convert a graph into
sequences by random permutations or random walks. In such         where  denotes a node ordering. It captures the complex joint
a way, those deep learning approaches which are applicable        probability of all nodes and edges in the graph. DeepGMG
to sequences can be directly used to process graphs. Deep         generates graphs by making a sequence of decisions, namely
Recursive Network Embedding (DRNE) [63] assumes a node's          whether to add a node, which node to add, whether to add
network embedding should approximate the aggregation of its       an edge, and which node to connect to the new node. The
neighborhood network embeddings. It adopts a Long Short-          decision process of generating nodes and edges is conditioned
Term Memory (LSTM) network [7] to aggregate a node's              on the node states and the graph state of a growing graph
neighbors. The reconstruction error of DRNE is defined as         updated by a RecGNN. In another work, GraphRNN [66]
                                                                  proposes a graph-level RNN and an edge-level RNN to model
          L = ||zv - LST M ({zu|u  N (v)})||2, (35)               the generation process of nodes and edges. The graph-level
                                                                  RNN adds a new node to a node sequence each time while
                        vV                                        the edge-level RNN produces a binary sequence indicating
                                                                  connections between the new node and the nodes previously
where zv is the network embedding of node v obtained by           generated in the sequence.
a dictionary look-up, and the LSTM network takes a random
sequence of node v's neighbors ordered by their node degree          Global approaches output a graph all at once. Graph Vari-
as inputs. As suggested by Equation 35, DRNE implicitly           ational Autoencoder (GraphVAE) [67] models the existence
learns network embeddings via an LSTM network rather than         of nodes and edges as independent random variables. By
using the LSTM network to generate network embeddings. It         assuming the posterior distribution q(z|G) defined by an
avoids the problem that the LSTM network is not invariant to      encoder and the generative distribution p(G|z) defined by
the permutation of node sequences. Network Representations        a decoder, GraphVAE optimizes the variational lower bound:
with Adversarially Regularized Autoencoders (NetRA) [64]
proposes a graph encoder-decoder framework with a general         L(, ; G) = Eq(z|G)[- log p(G|z)] + KL[q(z|G)||p(z)],
loss function, defined as                                                                                                                (38)

L = -EzPdata(z)(dist(z, dec(enc(z)))),                      (36)  where p(z) follows a Gaussian prior,  and  are learnable
                                                                  parameters. With a ConvGNN as the encoder and a simple
where dist(·) is the distance measure between the node            multi-layer perception as the decoder, GraphVAE outputs a
embedding z and the reconstructed z. The encoder and decoder      generated graph with its adjacency matrix, node attributes and
of NetRA are LSTM networks with random walks rooted on            edge attributes. It is challenging to control the global properties
each node v  V as inputs. Similar to ARVGA [62], NetRA            of generated graphs, such as graph connectivity, validity,
regularizes the learned network embeddings within a prior         and node compatibility. Regularized Graph Variational Au-
distribution via adversarial training. Although NetRA ignores     toencoder (RGVAE) [68] further imposes validity constraints
the node permutation variant problem of LSTM networks, the        on a graph variational autoencoder to regularize the output
experimental results validate the effectiveness of NetRA.         distribution of the decoder. Molecular Generative Adversarial
                                                                  Network (MolGAN) [69] integrates convGNNs [114], GANs
B. Graph Generation                                               [115] and reinforcement learning objectives to generate graphs
                                                                  with the desired properties. MolGAN consists of a generator
   With multiple graphs, GAEs are able to learn the gener-        and a discriminator, competing with each other to improve
ative distribution of graphs by encoding graphs into hidden       the authenticity of the generator. In MolGAN, the generator
representations and decoding a graph structure given hidden       tries to propose a fake graph along with its feature matrix
representations. The majority of GAEs for graph generation        while the discriminator aims to distinguish the fake sample
are designed to solve the molecular graph generation problem,     from the empirical data. Additionally, a reward network is
which has a high practical value in drug discovery. These         introduced in parallel with the discriminator to encourage the
methods either propose a new graph in a sequential manner         generated graphs to possess certain properties according to
or in a global manner.                                            an external evaluator. NetGAN [70] combines LSTMs [7]
                                                                  with Wasserstein GANs [116] to generate graphs from a
   Sequential approaches generate a graph by proposing nodes      random-walk-based approach. NetGAN trains a generator to
and edges step by step. Gomez et al. [111], Kusner et al. [112],  produce plausible random walks through an LSTM network
and Dai et al. [113] model the generation process of a string     and enforces a discriminator to identify fake random walks
representation of molecular graphs named SMILES with deep         from the real ones. After training, a new graph is derived by
CNNs and RNNs as the encoder and the decoder respectively.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                     15

normalizing a co-occurrence matrix of nodes computed based                   alternative solutions, CNN-based approaches tackle spatial-
on random walks produced by the generator.                                   temporal graphs in a non-recursive manner with the advantages
                                                                             of parallel computing, stable gradients, and low memory
   In brief, sequential approaches linearize graphs into se-                 requirements. As illustrated in Fig 2d, CNN-based approaches
quences. They can lose structural information due to the                     interleave 1D-CNN layers with graph convolutional layers to
presence of cycles. Global approaches produce a graph all                    learn temporal and spatial dependencies respectively. Assume
at once. They are not scalable to large graphs as the output                 the inputs to a spatial-temporal graph neural network is a
space of a GAE is up to O(n2).                                               tensor X  RT ×n×d, the 1D-CNN layer slides over X[:,i,:]
                                                                             along the time axis to aggregate temporal information for each
  VII. SPATIAL-TEMPORAL GRAPH NEURAL NETWORKS                                node while the graph convolutional layer operates on X[i,:,:]
                                                                             to aggregate spatial information at each time step. CGCN [74]
   Graphs in many real-world applications are dynamic both                   integrates 1D convolutional layers with ChebNet [21] or GCN
in terms of graph structures and graph inputs. Spatial-temporal              [22] layers. It constructs a spatial-temporal block by stacking a
graph neural networks (STGNNs) occupy important positions                    gated 1D convolutional layer, a graph convolutional layer and
in capturing the dynamicity of graphs. Methods under this                    another gated 1D convolutional layer in a sequential order.
category aim to model the dynamic node inputs while assum-                   ST-GCN [75] composes a spatial-temporal block using a 1D
ing interdependency between connected nodes. For example, a                  convolutional layer and a PGC layer (Equation 20).
traffic network consists of speed sensors placed on roads where
edge weights are determined by the distance between pairs of                    Previous methods all use a pre-defined graph structure. They
sensors. As the traffic condition of one road may depend on its              assume the pre-defined graph structure reflects the genuine
adjacent roads' conditions, it is necessary to consider spatial              dependency relationships among nodes. However, with many
dependency when performing traffic speed forecasting. As a                   snapshots of graph data in a spatial-temporal setting, it is
solution, STGNNs capture spatial and temporal dependencies                   possible to learn latent static graph structures automatically
of a graph simultaneously. The task of STGNNs can be                         from data. To realize this, Graph WaveNet [76] proposes a
forecasting future node values or labels, or predicting spatial-             self-adaptive adjacency matrix to perform graph convolutions.
temporal graph labels. STGNNs follow two directions, RNN-                    The self-adaptive adjacency matrix is defined as
based methods and CNN-based methods.
                                                                             Aadp = Sof tM ax(ReLU (E1E2T )),  (41)
   Most RNN-based approaches capture spatial-temporal de-
pendencies by filtering inputs and hidden states passed to a                 where the SoftMax function is computed along the row
recurrent unit using graph convolutions [48], [71], [72]. To                 dimension, E1 denotes the source node embedding and E2
illustrate this, suppose a simple RNN takes the form                         denotes the target node embedding with learnable parameters.
                                                                             By multiplying E1 with E2, one can get the dependency
H(t) = (WX(t) + UH(t-1) + b),                               (39)             weight between a source node and a target node. With a
                                                                             complex CNN-based spatial-temporal neural network, Graph
where X(t)  Rn×d is the node feature matrix at time step t.                  WaveNet performs well without being given an adjacency
After inserting graph convolution, Equation 39 becomes                       matrix.

H(t) = (Gconv(X(t), A; W) + Gconv(H(t-1), A; U) + b),                           Learning latent static spatial dependencies can help re-
                                                                       (40)  searchers discover interpretable and stable correlations among
                                                                             different entities in a network. However, in some circum-
where Gconv(·) is a graph convolutional layer. Graph Convo-                  stances, learning latent dynamic spatial dependencies may
lutional Recurrent Network (GCRN) [71] combines a LSTM                       further improve model precision. For example, in a traffic
network with ChebNet [21]. Diffusion Convolutional Recur-                    network, the travel time between two roads may depend on
rent Neural Network (DCRNN) [72] incorporates a proposed                     their current traffic conditions. GaAN [48] employs attention
diffusion graph convolutional layer (Equation 18) into a GRU                 mechanisms to learn dynamic spatial dependencies through
network. In addition, DCRNN adopts an encoder-decoder                        an RNN-based approach. An attention function is used to
framework to predict the future K steps of node values.                      update the edge weight between two connected nodes given
                                                                             their current node inputs. ASTGCN [77] further includes a
   Another parallel work uses node-level RNNs and edge-level                 spatial attention function and a temporal attention function
RNNs to handle different aspects of temporal information.                    to learn latent dynamic spatial dependencies and temporal
Structural-RNN [73] proposes a recurrent framework to predict                dependencies through a CNN-based approach. The common
node labels at each time step. It comprises two kinds of                     drawback of learning latent spatial dependencies is that it
RNNs, namely a node-RNN and an edge-RNN. The temporal                        needs to calculate the spatial dependency weight between each
information of each node and each edge is passed through a                   pair of nodes, which costs O(n2).
node-RNN and an edge-RNN respectively. To incorporate the
spatial information, a node-RNN takes the outputs of edge-                                           VIII. APPLICATIONS
RNNs as inputs. Since assuming different RNNs for different
nodes and edges significantly increases model complexity, it                    As graph-structured data are ubiquitous, GNNs have a wide
instead splits nodes and edges into semantic groups. Nodes or                variety of applications. In this section, we summarize the
edges in the same semantic group share the same RNN model,
which saves the computational cost.

   RNN-based approaches suffer from time-consuming itera-
tive propagation and gradient explosion/vanishing issues. As

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019           16

benchmark graph data sets, evaluation methods, and open-             C. Practical Applications
source implementation, respectively. We detail practical ap-
plications of GNNs in various domains.                                  GNNs have many applications across different tasks and
                                                                     domains. Despite general tasks which can be handled by
A. Data Sets                                                         each category of GNNs directly, including node classification,
                                                                     graph classification, network embedding, graph generation,
   We mainly sort data sets into four groups, namely citation        and spatial-temporal graph forecasting, other general graph-
networks, biochemical graphs, social networks, and others. In        related tasks such as node clustering [134], link prediction
Table VI, we summarize selected benchmark data sets. More            [135], and graph partitioning [136] can also be addressed by
details is given in the Supplementary Material A.                    GNNs. We detail some applications based on the following
                                                                     research domains.
B. Evaluation & Open-source Implementations
                                                                     Computer vision Applications of GNNs in computer vision
   Node classification and graph classification are common           include scene graph generation, point clouds classification, and
tasks to assess the performance of RecGNNs and ConvGNNs.             action recognition.

   Node Classification In node classification, most methods             Recognizing semantic relationships between objects facili-
follow a standard split of train/valid/test on benchmark data        tates the understanding of the meaning behind a visual scene.
sets including Cora, Citeseer, Pubmed, PPI, and Reddit. They         Scene graph generation models aim to parse an image into a
reported the average accuracy or F1 score on the test data set       semantic graph which consists of objects and their semantic
over multiple runs. A summarization of experimental results          relationships [137], [138], [139]. Another application inverses
of methods can be found in the Supplementary Material B. It          the process by generating realistic images given scene graphs
should be noted that these results do not necessarily represent      [140]. As natural language can be parsed as semantic graphs
a rigorous comparison. Shchur et al. identified [131] two            where each word represents an object, it is a promising
pitfalls in evaluating the performance GNNs on node classifi-        solution to synthesize images given textual descriptions.
cation. First, using the same train/valid/test split throughout all
experiments underestimates the generalization error. Second,            Classifying and segmenting points clouds enables LiDAR
different methods employed different training techniques such        devices to `see' the surrounding environment. A point cloud
as hyper-parameter tuning, parameter initialization, learning        is a set of 3D points recorded by LiDAR scans. [141], [142],
rate decay, and early stopping. For a relatively fair comparison,    [143] convert point clouds into k-nearest neighbor graphs
we refer the readers to Shchur et al. [131].                         or superpoint graphs and use ConvGNNs to explore the
                                                                     topological structure.
   Graph Classification In graph classification, researchers
often adopt 10-fold cross validation (cv) for model evaluation.         Identifying human actions contained in videos facilitates a
However, as pointed out by [132], the experimental settings          better understanding of video content from a machine aspect.
are ambiguous and not unified across different works. In             Some solutions detect the locations of human joints in video
particular, [132] raises the concern of the correct usage of         clips. Human joints which are linked by skeletons naturally
data splits for model selection versus model assessment. An          form a graph. Given the time series of human joint locations,
often encountered problem is that the external test set of each      [73], [75] apply STGNNs to learn human action patterns.
fold is used both for model selection and risk assessment.
[132] compare GNNs in a standardized and uniform evaluation             Moreover, the number of applicable directions of GNNs
framework. They apply an external 10 fold CV to get an               in computer vision is still growing. It includes human-object
estimate of the generalization performance of a model and an         interaction [144], few-shot image classification [145], [146],
inner holdout technique with a 90%/10% training/validation           [147], semantic segmentation [148], [149], visual reasoning
split for model selection. An alternative procedure would be a       [150], and question answering [151].
double cv method, which uses an external k fold cv for model
assessment and an inner k fold cv for model selection. We refer      Natural language processing A common application of
the readers to [132] for a detailed and rigorous comparison of       GNNs in natural language processing is text classification.
GNN methods for graph classification.                                GNNs utilize the inter-relations of documents or words to infer
                                                                     document labels [22], [42], [43].
   Open-source implementations facilitate the work of base-
line experiments in deep learning research. In the Supple-              Despite the fact that natural language data exhibit a sequen-
mentary Material C, we provide the hyperlinks of the open-           tial order, they may also contain an internal graph structure,
source implementations of the GNN models reviewed in this            such as a syntactic dependency tree. A syntactic dependency
paper. Noticeably, Fey et al. [92] published a geometric             tree defines the syntactic relations among words in a sentence.
learning library in PyTorch named PyTorch Geometric 4,               Marcheggiani et al. [152] propose the Syntactic GCN which
which implements many GNNs. Most recently, the Deep                  runs on top of a CNN/RNN sentence encoder. The Syntactic
Graph Library (DGL) 5 [133] is released which provides a             GCN aggregates hidden word representations based on the
fast implementation of many GNNs on top of popular deep              syntactic dependency tree of a sentence. Bastings et al. [153]
learning platforms such as PyTorch and MXNet.                        apply the Syntactic GCN to the task of neural machine transla-
                                                                     tion. Marcheggiani et al. [154] further adopt the same model
   4https://github.com/rusty1s/pytorch geometric                     as Bastings et al. [153] to handle the semantic dependency
   5https://www.dgl.ai/                                              graph of a sentence.

                                                                        Graph-to-sequence learning learns to generate sentences
                                                                     with the same meaning given a semantic graph of abstract

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                                  17

                               TABLE VI: Summary of selected benchmark data sets.

Category  Data set     Source  # Graphs  # Nodes(Avg.)      # Edges (Avg.)  #Features  # Classes  Citation
Citation
Networks  Cora         [117]   1         2708               5429            1433       7          [22], [23], [25], [41], [43], [44], [45]
                                                                                                  [49], [50], [51], [53], [56], [61], [62]
Bio-      Citeseer     [117]   1         3327               4732            3703       6          [22], [41], [43], [45], [50], [51], [53]
chemical                                                                                          [56], [61], [62]
Graphs    Pubmed       [117]   1         19717              44338           500        3          [18], [22], [25], [41], [43], [44], [45]
                                                                                                  [49], [51], [53], [55], [56], [61], [62]
Social    DBLP (v11)   [118]   1         4107340            36624464        -          -          [70], [95]
Networks                                                                                          [64], [70], [99]
Others    PPI          [119]   24        56944              818716          50         121        [18], [42], [43], [48], [45], [50], [55]
                                                                                                  [56], [58], [64]
          NCI-1        [120]   4110      29.87              32.30           37         2          [25], [26], [46], [52], [57], [96], [98]
          MUTAG        [121]   188       17.93              19.79           7          2          [25], [26], [46], [52], [57], [96]
          D&D          [122]   1178      284.31             715.65          82         2          [26], [46], [52], [54], [96], [98]
          PROTEIN      [123]   1113      39.06              72.81           4          2          [26], [46], [52], [54], [57]
          PTC          [124]   344       25.5               -               19         2          [25], [26], [46], [52], [57]
          QM9          [125]   133885    -                  -               -          -          [27], [69]
          Alchemy      [126]   119487    -                  -               -          -          -
          Reddit       [42]    1         232965             11606919        602        41         [42], [48], [49], [50], [51], [56]
          BlogCatalog  [127]   1         10312              333983          -          39         [18], [55], [60], [64]
          MNIST        [128]   70000     784                -               1          10         [19], [23], [21], [44], [96]
          METR-LA      [129]   1         207                1515            2          -          [48], [72], [76]
          Nell         [130]   1         65755              266144          61278      210        [22], [41], [50]

words (known as Abstract Meaning Representation). Song               molecule/compound graph, atoms are considered as nodes,
et al. [155] propose a graph-LSTM to encode graph-level              and chemical bonds are treated as edges. Node classification,
semantic information. Beck et al. [156] apply a GGNN [17]            graph classification, and graph generation are the three main
to graph-to-sequence learning and neural machine translation.        tasks targeting molecular/compound graphs in order to learn
The inverse task is sequence-to-graph learning. Generating a         molecular fingerprints [85], [86], to predict molecular proper-
semantic or knowledge graph given a sentence is very useful          ties [27], to infer protein interfaces [164], and to synthesize
in knowledge discovery [157], [158].                                 chemical compounds [65], [69], [165].

Traffic Accurately forecasting traffic speed, volume or the          Others The application of GNNs is not limited to the afore-
density of roads in traffic networks is fundamentally important      mentioned domains and tasks. There have been explorations
in a smart transportation system. [48], [72], [74] address the       of applying GNNs to a variety of problems such as program
traffic prediction problem using STGNNs. They consider the           verification [17], program reasoning [166], social influence
traffic network as a spatial-temporal graph where the nodes          prediction [167], adversarial attacks prevention [168], electri-
are sensors installed on roads, the edges are measured by the        cal health records modeling [169], [170], brain networks [171],
distance between pairs of nodes, and each node has the average       event detection [172], and combinatorial optimization [173].
traffic speed within a window as dynamic input features.
Another industrial-level application is taxi-demand prediction.                           IX. FUTURE DIRECTIONS
Given historical taxi demands, location information, weather
data, and event features, Yao et al. [159] incorporate LSTM,            Though GNNs have proven their power in learning graph
CNN and network embeddings trained by LINE [160] to form             data, challenges still exist due to the complexity of graphs. In
a joint representation for each location to predict the number       this section, we suggest four future directions of GNNs.
of taxis demanded for a location within a time interval.
                                                                     Model depth The success of deep learning lies in deep neural
Recommender systems Graph-based recommender systems                  architectures [174]. However, Li et al. show that the perfor-
take items and users as nodes. By leveraging the relations           mance of a ConvGNN drops dramatically with an increase
between items and items, users and users, users and items,           in the number of graph convolutional layers [53]. As graph
as well as content information, graph-based recommender              convolutions push representations of adjacent nodes closer
systems are able to produce high-quality recommendations.            to each other, in theory, with an infinite number of graph
The key to a recommender system is to score the importance of        convolutional layers, all nodes' representations will converge
an item to a user. As a result, it can be cast as a link prediction  to a single point [53]. This raises the question of whether going
problem. To predict the missing links between users and items,       deep is still a good strategy for learning graph data.
Van et al. [161] and Ying et al. [162] propose a GAE which
uses ConvGNNs as encoders. Monti et al. [163] combine                Scalability trade-off The scalability of GNNs is gained at
RNNs with graph convolutions to learn the underlying process         the price of corrupting graph completeness. Whether using
that generates the known ratings.                                    sampling or clustering, a model will lose part of the graph
                                                                     information. By sampling, a node may miss its influential
Chemistry In the field of chemistry, researchers apply GNNs          neighbors. By clustering, a graph may be deprived of a distinct
to study the graph structure of molecules/compounds. In a            structural pattern. How to trade-off algorithm scalability and
                                                                     graph integrity could be a future research direction.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                       18

Heterogenity The majority of current GNNs assume homo-                            [9] M. M. Bronstein, J. Bruna, Y. LeCun, A. Szlam, and P. Vandergheynst,
geneous graphs. It is difficult to directly apply current GNNs                         "Geometric deep learning: going beyond euclidean data," IEEE Signal
to heterogeneous graphs, which may contain different types of                          Processing Magazine, vol. 34, no. 4, pp. 18­42, 2017.
nodes and edges, or different forms of node and edge inputs,
such as images and text. Therefore, new methods should be                        [10] W. L. Hamilton, R. Ying, and J. Leskovec, "Representation learning
developed to handle heterogeneous graphs.                                              on graphs: Methods and applications," in Proc. of NIPS, 2017, pp.
                                                                                       1024­1034.
Dynamicity Graphs are in nature dynamic in a way that nodes
or edges may appear or disappear, and that node/edge inputs                      [11] P. W. Battaglia, J. B. Hamrick, V. Bapst, A. Sanchez-Gonzalez,
may change time by time. New graph convolutions are needed                             V. Zambaldi, M. Malinowski, A. Tacchetti, D. Raposo, A. Santoro,
to adapt to the dynamicity of graphs. Although the dynamicity                          R. Faulkner et al., "Relational inductive biases, deep learning, and
of graphs can be partly addressed by STGNNs, few of them                               graph networks," arXiv preprint arXiv:1806.01261, 2018.
consider how to perform graph convolutions in the case of
dynamic spatial relations.                                                       [12] J. B. Lee, R. A. Rossi, S. Kim, N. K. Ahmed, and E. Koh, "Attention
                                                                                       models in graphs: A survey," arXiv preprint arXiv:1807.07984, 2018.
                           X. CONCLUSION
                                                                                 [13] A. Sperduti and A. Starita, "Supervised neural networks for the
   In this survey, we conduct a comprehensive overview of                              classification of structures," IEEE Transactions on Neural Networks,
graph neural networks. We provide a taxonomy which groups                              vol. 8, no. 3, pp. 714­735, 1997.
graph neural networks into four categories: recurrent graph
neural networks, convolutional graph neural networks, graph                      [14] M. Gori, G. Monfardini, and F. Scarselli, "A new model for learning in
autoencoders, and spatial-temporal graph neural networks. We                           graph domains," in Proc. of IJCNN, vol. 2. IEEE, 2005, pp. 729­734.
provide a thorough review, comparisons, and summarizations
of the methods within or between categories. Then we intro-                      [15] F. Scarselli, M. Gori, A. C. Tsoi, M. Hagenbuchner, and G. Monfardini,
duce a wide range of applications of graph neural networks.                            "The graph neural network model," IEEE Transactions on Neural
Data sets, open-source codes, and model assessment for graph                           Networks, vol. 20, no. 1, pp. 61­80, 2009.
neural networks are summarized. Finally, we suggest four
future directions for graph neural networks.                                     [16] C. Gallicchio and A. Micheli, "Graph echo state networks," in IJCNN.
                                                                                       IEEE, 2010, pp. 1­8.
                        ACKNOWLEDGMENT
                                                                                 [17] Y. Li, D. Tarlow, M. Brockschmidt, and R. Zemel, "Gated graph
   This research was funded by the Australian Government                               sequence neural networks," in Proc. of ICLR, 2015.
through the Australian Research Council (ARC) under grants
1) LP160100630 partnership with Australia Government De-                         [18] H. Dai, Z. Kozareva, B. Dai, A. Smola, and L. Song, "Learning steady-
partment of Health and 2) LP150100671 partnership with                                 states of iterative algorithms over graphs," in Proc. of ICML, 2018, pp.
Australia Research Alliance for Children and Youth (ARACY)                             1114­1122.
and Global Business College Australia (GBCA).
                                                                                 [19] J. Bruna, W. Zaremba, A. Szlam, and Y. LeCun, "Spectral networks
                             REFERENCES                                                and locally connected networks on graphs," in Proc. of ICLR, 2014.

   [1] J. Redmon, S. Divvala, R. Girshick, and A. Farhadi, "You only look        [20] M. Henaff, J. Bruna, and Y. LeCun, "Deep convolutional networks on
        once: Unified, real-time object detection," in Proc. of CVPR, 2016, pp.        graph-structured data," arXiv preprint arXiv:1506.05163, 2015.
        779­788.
                                                                                 [21] M. Defferrard, X. Bresson, and P. Vandergheynst, "Convolutional
   [2] S. Ren, K. He, R. Girshick, and J. Sun, "Faster r-cnn: Towards real-            neural networks on graphs with fast localized spectral filtering," in
        time object detection with region proposal networks," in Proc. of NIPS,        Proc. of NIPS, 2016, pp. 3844­3852.
        2015, pp. 91­99.
                                                                                 [22] T. N. Kipf and M. Welling, "Semi-supervised classification with graph
   [3] M.-T. Luong, H. Pham, and C. D. Manning, "Effective approaches to               convolutional networks," in Proc. of ICLR, 2017.
        attention-based neural machine translation," in Proc. of EMNLP, 2015,
        pp. 1412­1421.                                                           [23] R. Levie, F. Monti, X. Bresson, and M. M. Bronstein, "Cayleynets:
                                                                                       Graph convolutional neural networks with complex rational spectral
   [4] Y. Wu, M. Schuster, Z. Chen, Q. V. Le, M. Norouzi, W. Macherey,                 filters," IEEE Transactions on Signal Processing, vol. 67, no. 1, pp.
        M. Krikun, Y. Cao, Q. Gao, K. Macherey et al., "Google's neural                97­109, 2017.
        machine translation system: Bridging the gap between human and
        machine translation," arXiv preprint arXiv:1609.08144, 2016.             [24] A. Micheli, "Neural network for graphs: A contextual constructive
                                                                                       approach," IEEE Transactions on Neural Networks, vol. 20, no. 3, pp.
   [5] G. Hinton, L. Deng, D. Yu, G. E. Dahl, A.-r. Mohamed, N. Jaitly,                498­511, 2009.
        A. Senior, V. Vanhoucke, P. Nguyen, T. N. Sainath et al., "Deep neural
        networks for acoustic modeling in speech recognition: The shared         [25] J. Atwood and D. Towsley, "Diffusion-convolutional neural networks,"
        views of four research groups," IEEE Signal processing magazine,               in Proc. of NIPS, 2016, pp. 1993­2001.
        vol. 29, no. 6, pp. 82­97, 2012.
                                                                                 [26] M. Niepert, M. Ahmed, and K. Kutzkov, "Learning convolutional
   [6] Y. LeCun, Y. Bengio et al., "Convolutional networks for images,                 neural networks for graphs," in Proc. of ICML, 2016, pp. 2014­2023.
        speech, and time series," The handbook of brain theory and neural
        networks, vol. 3361, no. 10, p. 1995, 1995.                              [27] J. Gilmer, S. S. Schoenholz, P. F. Riley, O. Vinyals, and G. E. Dahl,
                                                                                       "Neural message passing for quantum chemistry," in Proc. of ICML,
   [7] S. Hochreiter and J. Schmidhuber, "Long short-term memory," Neural              2017, pp. 1263­1272.
        computation, vol. 9, no. 8, pp. 1735­1780, 1997.
                                                                                 [28] P. Cui, X. Wang, J. Pei, and W. Zhu, "A survey on network embedding,"
   [8] P. Vincent, H. Larochelle, I. Lajoie, Y. Bengio, and P.-A. Manzagol,            IEEE Transactions on Knowledge and Data Engineering, 2017.
        "Stacked denoising autoencoders: Learning useful representations in
        a deep network with a local denoising criterion," Journal of machine     [29] D. Zhang, J. Yin, X. Zhu, and C. Zhang, "Network representation
        learning research, vol. 11, no. Dec, pp. 3371­3408, 2010.                      learning: A survey," IEEE Transactions on Big Data, 2018.

                                                                                 [30] H. Cai, V. W. Zheng, and K. Chang, "A comprehensive survey of graph
                                                                                       embedding: problems, techniques and applications," IEEE Transactions
                                                                                       on Knowledge and Data Engineering, 2018.

                                                                                 [31] P. Goyal and E. Ferrara, "Graph embedding techniques, applications,
                                                                                       and performance: A survey," Knowledge-Based Systems, vol. 151, pp.
                                                                                       78­94, 2018.

                                                                                 [32] S. Pan, J. Wu, X. Zhu, C. Zhang, and Y. Wang, "Tri-party deep network
                                                                                       representation," in Proc. of IJCAI, 2016, pp. 1895­1901.

                                                                                 [33] X. Shen, S. Pan, W. Liu, Y.-S. Ong, and Q.-S. Sun, "Discrete network
                                                                                       embedding," in Proc. of IJCAI, 2018, pp. 3549­3555.

                                                                                 [34] H. Yang, S. Pan, P. Zhang, L. Chen, D. Lian, and C. Zhang, "Binarized
                                                                                       attributed network embedding," in Proc. of ICDM. IEEE, 2018.

                                                                                 [35] B. Perozzi, R. Al-Rfou, and S. Skiena, "Deepwalk: Online learning of
                                                                                       social representations," in Proc. of KDD. ACM, 2014, pp. 701­710.

                                                                                 [36] S. V. N. Vishwanathan, N. N. Schraudolph, R. Kondor, and K. M.
                                                                                       Borgwardt, "Graph kernels," Journal of Machine Learning Research,
                                                                                       vol. 11, no. Apr, pp. 1201­1242, 2010.

                                                                                 [37] N. Shervashidze, P. Schweitzer, E. J. v. Leeuwen, K. Mehlhorn,
                                                                                       and K. M. Borgwardt, "Weisfeiler-lehman graph kernels," Journal of
                                                                                       Machine Learning Research, vol. 12, no. Sep, pp. 2539­2561, 2011.

                                                                                 [38] N. Navarin and A. Sperduti, "Approximated neighbours minhash graph
                                                                                       node kernel." in Proc. of ESANN, 2017.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                       19

[39] N. M. Kriege, F. D. Johansson, and C. Morris, "A survey on graph            [70] A. Bojchevski, O. Shchur, D. Zu¨gner, and S. Gu¨nnemann, "Netgan:
      kernels," arXiv preprint arXiv:1903.11835, 2019.                                 Generating graphs via random walks," in Proc. of ICML, 2018.

[40] R. Li, S. Wang, F. Zhu, and J. Huang, "Adaptive graph convolutional         [71] Y. Seo, M. Defferrard, P. Vandergheynst, and X. Bresson, "Structured
      neural networks," in Proc. of AAAI, 2018, pp. 3546­3553.                         sequence modeling with graph convolutional recurrent networks," in
                                                                                       International Conference on Neural Information Processing. Springer,
[41] C. Zhuang and Q. Ma, "Dual graph convolutional networks for graph-                2018, pp. 362­373.
      based semi-supervised classification," in WWW, 2018, pp. 499­508.
                                                                                 [72] Y. Li, R. Yu, C. Shahabi, and Y. Liu, "Diffusion convolutional recurrent
[42] W. Hamilton, Z. Ying, and J. Leskovec, "Inductive representation                  neural network: Data-driven traffic forecasting," in Proc. of ICLR, 2018.
      learning on large graphs," in Proc. of NIPS, 2017, pp. 1024­1034.
                                                                                 [73] A. Jain, A. R. Zamir, S. Savarese, and A. Saxena, "Structural-rnn:
[43] P. Velickovic, G. Cucurull, A. Casanova, A. Romero, P. Lio, and                   Deep learning on spatio-temporal graphs," in Proc. of CVPR, 2016,
      Y. Bengio, "Graph attention networks," in Proc. of ICLR, 2017.                   pp. 5308­5317.

[44] F. Monti, D. Boscaini, J. Masci, E. Rodola, J. Svoboda, and M. M.           [74] B. Yu, H. Yin, and Z. Zhu, "Spatio-temporal graph convolutional
      Bronstein, "Geometric deep learning on graphs and manifolds using                networks: A deep learning framework for traffic forecasting," in Proc.
      mixture model cnns," in Proc. of CVPR, 2017, pp. 5115­5124.                      of IJCAI, 2018, pp. 3634­3640.

[45] H. Gao, Z. Wang, and S. Ji, "Large-scale learnable graph convolutional      [75] S. Yan, Y. Xiong, and D. Lin, "Spatial temporal graph convolutional
      networks," in Proc. of KDD. ACM, 2018, pp. 1416­1424.                            networks for skeleton-based action recognition," in Proc. of AAAI,
                                                                                       2018.
[46] D. V. Tran, A. Sperduti et al., "On filter size in graph convolutional
      networks," in SSCI. IEEE, 2018, pp. 1534­1541.                             [76] Z. Wu, S. Pan, G. Long, J. Jiang, and C. Zhang, "Graph wavenet for
                                                                                       deep spatial-temporal graph modeling," in Proc. of IJCAI, 2019.
[47] D. Bacciu, F. Errica, and A. Micheli, "Contextual graph markov model:
      A deep and generative approach to graph processing," in Proc. of ICML,     [77] S. Guo, Y. Lin, N. Feng, C. Song, and H. Wan, "Attention based spatial-
      2018.                                                                            temporal graph convolutional networks for traffic flow forecasting," in
                                                                                       Proc. of AAAI, 2019.
[48] J. Zhang, X. Shi, J. Xie, H. Ma, I. King, and D.-Y. Yeung, "Gaan: Gated
      attention networks for learning on large and spatiotemporal graphs," in    [78] S. Pan, J. Wu, X. Zhu, C. Zhang, and P. S. Yu, "Joint structure feature
      Proc. of UAI, 2018.                                                              exploration and regularization for multi-task graph classification," IEEE
                                                                                       Transactions on Knowledge and Data Engineering, vol. 28, no. 3, pp.
[49] J. Chen, T. Ma, and C. Xiao, "Fastgcn: fast learning with graph                   715­728, 2016.
      convolutional networks via importance sampling," in Proc. of ICLR,
      2018.                                                                      [79] S. Pan, J. Wu, X. Zhu, G. Long, and C. Zhang, "Task sensitive
                                                                                       feature exploration and learning for multitask graph classification,"
[50] J. Chen, J. Zhu, and L. Song, "Stochastic training of graph convolu-              IEEE transactions on cybernetics, vol. 47, no. 3, pp. 744­758, 2017.
      tional networks with variance reduction," in Proc. of ICML, 2018, pp.
      941­949.                                                                   [80] A. Micheli, D. Sona, and A. Sperduti, "Contextual processing of
                                                                                       structured data by recursive cascade correlation," IEEE Transactions
[51] W. Huang, T. Zhang, Y. Rong, and J. Huang, "Adaptive sampling                     on Neural Networks, vol. 15, no. 6, pp. 1396­1410, 2004.
      towards fast graph representation learning," in Proc. of NeurIPS, 2018,
      pp. 4563­4572.                                                             [81] K. Cho, B. Van Merrie¨nboer, C. Gulcehre, D. Bahdanau, F. Bougares,
                                                                                       H. Schwenk, and Y. Bengio, "Learning phrase representations using
[52] M. Zhang, Z. Cui, M. Neumann, and Y. Chen, "An end-to-end deep                    rnn encoder-decoder for statistical machine translation," in Proc. of
      learning architecture for graph classification," in Proc. of AAAI, 2018.         EMNLP, 2014, pp. 1724­1734.

[53] Q. Li, Z. Han, and X.-M. Wu, "Deeper insights into graph convolutional      [82] D. I. Shuman, S. K. Narang, P. Frossard, A. Ortega, and P. Van-
      networks for semi-supervised learning," in Proc. of AAAI, 2018.                  dergheynst, "The emerging field of signal processing on graphs: Ex-
                                                                                       tending high-dimensional data analysis to networks and other irregular
[54] Z. Ying, J. You, C. Morris, X. Ren, W. Hamilton, and J. Leskovec, "Hi-            domains," IEEE Signal Processing Magazine, vol. 30, no. 3, pp. 83­98,
      erarchical graph representation learning with differentiable pooling," in        2013.
      Proc. of NeurIPS, 2018, pp. 4801­4811.
                                                                                 [83] A. Sandryhaila and J. M. Moura, "Discrete signal processing on
[55] Z. Liu, C. Chen, L. Li, J. Zhou, X. Li, and L. Song, "Geniepath: Graph            graphs," IEEE transactions on signal processing, vol. 61, no. 7, pp.
      neural networks with adaptive receptive paths," in Proc. of AAAI, 2019.          1644­1656, 2013.

[56] P. Velickovic´, W. Fedus, W. L. Hamilton, P. Lio`, Y. Bengio, and R. D.     [84] S. Chen, R. Varma, A. Sandryhaila, and J. Kovacevic´, "Discrete signal
      Hjelm, "Deep graph infomax," in Proc. of ICLR, 2019.                             processing on graphs: Sampling theory," IEEE Transactions on Signal
                                                                                       Processing, vol. 63, no. 24, pp. 6510­6523, 2015.
[57] K. Xu, W. Hu, J. Leskovec, and S. Jegelka, "How powerful are graph
      neural networks," in Proc. of ICLR, 2019.                                  [85] D. K. Duvenaud, D. Maclaurin, J. Iparraguirre, R. Bombarell, T. Hirzel,
                                                                                       A. Aspuru-Guzik, and R. P. Adams, "Convolutional networks on graphs
[58] W.-L. Chiang, X. Liu, S. Si, Y. Li, S. Bengio, and C.-J. Hsieh,                   for learning molecular fingerprints," in Proc. of NIPS, 2015, pp. 2224­
      "Cluster-gcn: An efficient algorithm for training deep and large graph           2232.
      convolutional networks," in Proc. of KDD. ACM, 2019.
                                                                                 [86] S. Kearnes, K. McCloskey, M. Berndl, V. Pande, and P. Riley,
[59] S. Cao, W. Lu, and Q. Xu, "Deep neural networks for learning graph                "Molecular graph convolutions: moving beyond fingerprints," Journal
      representations," in Proc. of AAAI, 2016, pp. 1145­1152.                         of computer-aided molecular design, vol. 30, no. 8, pp. 595­608, 2016.

[60] D. Wang, P. Cui, and W. Zhu, "Structural deep network embedding,"           [87] K. T. Schu¨tt, F. Arbabzadah, S. Chmiela, K. R. Mu¨ller, and
      in Proc. of KDD. ACM, 2016, pp. 1225­1234.                                       A. Tkatchenko, "Quantum-chemical insights from deep tensor neural
                                                                                       networks," Nature communications, vol. 8, p. 13890, 2017.
[61] T. N. Kipf and M. Welling, "Variational graph auto-encoders," NIPS
      Workshop on Bayesian Deep Learning, 2016.                                  [88] J. B. Lee, R. Rossi, and X. Kong, "Graph classification using structural
                                                                                       attention," in Proc. of KDD. ACM, 2018, pp. 1666­1674.
[62] S. Pan, R. Hu, G. Long, J. Jiang, L. Yao, and C. Zhang, "Adversarially
      regularized graph autoencoder for graph embedding." in Proc. of IJCAI,     [89] S. Abu-El-Haija, B. Perozzi, R. Al-Rfou, and A. A. Alemi, "Watch
      2018, pp. 2609­2615.                                                             your step: Learning node embeddings via graph attention," in Proc. of
                                                                                       NeurIPS, 2018, pp. 9197­9207.
[63] K. Tu, P. Cui, X. Wang, P. S. Yu, and W. Zhu, "Deep recursive network
      embedding with regular equivalence," in Proc. of KDD. ACM, 2018,           [90] J. Masci, D. Boscaini, M. Bronstein, and P. Vandergheynst, "Geodesic
      pp. 2357­2366.                                                                   convolutional neural networks on riemannian manifolds," in Proc. of
                                                                                       CVPR Workshops, 2015, pp. 37­45.
[64] W. Yu, C. Zheng, W. Cheng, C. C. Aggarwal, D. Song, B. Zong,
      H. Chen, and W. Wang, "Learning deep network representations with          [91] D. Boscaini, J. Masci, E. Rodola`, and M. Bronstein, "Learning shape
      adversarially regularized autoencoders," in Proc. of AAAI. ACM, 2018,            correspondence with anisotropic convolutional neural networks," in
      pp. 2663­2671.                                                                   Proc. of NIPS, 2016, pp. 3189­3197.

[65] Y. Li, O. Vinyals, C. Dyer, R. Pascanu, and P. Battaglia, "Learning         [92] M. Fey, J. E. Lenssen, F. Weichert, and H. Mu¨ller, "Splinecnn: Fast
      deep generative models of graphs," in Proc. of ICML, 2018.                       geometric deep learning with continuous b-spline kernels," in Proc. of
                                                                                       CVPR, 2018, pp. 869­877.
[66] J. You, R. Ying, X. Ren, W. L. Hamilton, and J. Leskovec, "Graphrnn:
      A deep generative model for graphs," Proc. of ICML, 2018.                  [93] B. Weisfeiler and A. Lehman, "A reduction of a graph to a canon-
                                                                                       ical form and an algebra arising during this reduction," Nauchno-
[67] M. Simonovsky and N. Komodakis, "Graphvae: Towards generation of                  Technicheskaya Informatsia, vol. 2, no. 9, pp. 12­16, 1968.
      small graphs using variational autoencoders," in ICANN. Springer,
      2018, pp. 412­422.                                                         [94] B. L. Douglas, "The weisfeiler-lehman method and graph isomorphism
                                                                                       testing," arXiv preprint arXiv:1101.5211, 2011.
[68] T. Ma, J. Chen, and C. Xiao, "Constrained generation of semantically
      valid graphs via regularizing variational autoencoders," in Proc. of
      NeurIPS, 2018, pp. 7110­7121.

[69] N. De Cao and T. Kipf, "MolGAN: An implicit generative model
      for small molecular graphs," ICML 2018 workshop on Theoretical
      Foundations and Applications of Deep Generative Models, 2018.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                        20

 [95] T. Pham, T. Tran, D. Q. Phung, and S. Venkatesh, "Column networks                   orbital energies and hydrophobicity," Journal of medicinal chemistry,
        for collective classification," in Proc. of AAAI, 2017, pp. 2485­2491.            vol. 34, no. 2, pp. 786­797, 1991.
                                                                                  [122] P. D. Dobson and A. J. Doig, "Distinguishing enzyme structures from
 [96] M. Simonovsky and N. Komodakis, "Dynamic edgeconditioned filters                    non-enzymes without alignments," Journal of molecular biology, vol.
        in convolutional neural networks on graphs," in Proc. of CVPR, 2017.              330, no. 4, pp. 771­783, 2003.
                                                                                  [123] K. M. Borgwardt, C. S. Ong, S. Scho¨nauer, S. Vishwanathan, A. J.
 [97] T. Derr, Y. Ma, and J. Tang, "Signed graph convolutional network," in               Smola, and H.-P. Kriegel, "Protein function prediction via graph
        Proc. of ICDM, 2018.                                                              kernels," Bioinformatics, vol. 21, no. suppl 1, pp. i47­i56, 2005.
                                                                                  [124] H. Toivonen, A. Srinivasan, R. D. King, S. Kramer, and C. Helma,
 [98] F. P. Such, S. Sah, M. A. Dominguez, S. Pillai, C. Zhang, A. Michael,               "Statistical evaluation of the predictive toxicology challenge 2000­
        N. D. Cahill, and R. Ptucha, "Robust spatial filtering with graph                 2001," Bioinformatics, vol. 19, no. 10, pp. 1183­1193, 2003.
        convolutional neural networks," IEEE Journal of Selected Topics in        [125] R. Ramakrishnan, P. O. Dral, M. Rupp, and O. A. Von Lilienfeld,
        Signal Processing, vol. 11, no. 6, pp. 884­896, 2017.                             "Quantum chemistry structures and properties of 134 kilo molecules,"
                                                                                          Scientific data, vol. 1, p. 140022, 2014.
 [99] X. Wang, H. Ji, C. Shi, B. Wang, C. Peng, Y. P., and Y. Ye,                 [126] G. Chen, P. Chen, C.-Y. Hsieh, C.-K. Lee, B. Liao, R. Liao, W. Liu,
        "Heterogeneous graph attention network," in WWW, 2019.                            J. Qiu, Q. Sun, J. Tang et al., "Alchemy: A quantum chemistry dataset
                                                                                          for benchmarking ai models," arXiv preprint arXiv:1906.09427, 2019.
[100] I. S. Dhillon, Y. Guan, and B. Kulis, "Weighted graph cuts without          [127] L. Tang and H. Liu, "Relational learning via latent social dimensions,"
        eigenvectors a multilevel approach," IEEE transactions on pattern                 in Proc. of KDD. ACM, 2009, pp. 817­826.
        analysis and machine intelligence, vol. 29, no. 11, pp. 1944­1957,        [128] Y. LeCun, L. Bottou, Y. Bengio, P. Haffner et al., "Gradient-based
        2007.                                                                             learning applied to document recognition," Proceedings of the IEEE,
                                                                                          vol. 86, no. 11, pp. 2278­2324, 1998.
[101] O. Vinyals, S. Bengio, and M. Kudlur, "Order matters: Sequence to           [129] H. Jagadish, J. Gehrke, A. Labrinidis, Y. Papakonstantinou, J. M.
        sequence for sets," in Proc. of ICLR, 2016.                                       Patel, R. Ramakrishnan, and C. Shahabi, "Big data and its technical
                                                                                          challenges," Communications of the ACM, vol. 57, no. 7, pp. 86­94,
[102] J. Lee, I. Lee, and J. Kang, "Self-attention graph pooling," in Proc. of            2014.
        ICML, 2019, pp. 3734­3743.                                                [130] A. Carlson, J. Betteridge, B. Kisiel, B. Settles, E. R. Hruschka Jr,
                                                                                          and T. M. Mitchell, "Toward an architecture for never-ending language
[103] F. Scarselli, A. C. Tsoi, and M. Hagenbuchner, "The vapnik­                         learning." in Proc. of AAAI, 2010, pp. 1306­1313.
        chervonenkis dimension of graph and recursive neural networks,"           [131] O. Shchur, M. Mumme, A. Bojchevski, and S. Gu¨nnemann, "Pitfalls
        Neural Networks, vol. 108, pp. 248­259, 2018.                                     of graph neural network evaluation," in NeurIPS workshop, 2018.
                                                                                  [132] Anonymous, "A fair comparison of graph neural networks for graph
[104] H. Maron, H. Ben-Hamu, N. Shamir, and Y. Lipman, "Invariant and                     classification," in Submitted to ICLR, 2020, under review. [Online].
        equivariant graph networks," in ICLR, 2019.                                       Available: https://openreview.net/forum?id=HygDF6NFPB
                                                                                  [133] M. Wang, L. Yu, D. Zheng, Q. Gan, Y. Gai, Z. Ye, M. Li, J. Zhou,
[105] K. Hornik, M. Stinchcombe, and H. White, "Multilayer feedforward                    Q. Huang, C. Ma, Z. Huang, Q. Guo, H. Zhang, H. Lin, J. Zhao, J. Li,
        networks are universal approximators," Neural networks, vol. 2, no. 5,            A. J. Smola, and Z. Zhang, "Deep graph library: Towards efficient and
        pp. 359­366, 1989.                                                                scalable deep learning on graphs," in ICLR Workshop on Representation
                                                                                          Learning on Graphs and Manifolds, 2019.
[106] B. Hammer, A. Micheli, and A. Sperduti, "Universal approximation            [134] C. Wang, S. Pan, G. Long, X. Zhu, and J. Jiang, "Mgae: Marginalized
        capability of cascade correlation for structures," Neural Computation,            graph autoencoder for graph clustering," in Proc. of CIKM. ACM,
        vol. 17, no. 5, pp. 1109­1159, 2005.                                              2017, pp. 889­898.
                                                                                  [135] M. Zhang and Y. Chen, "Link prediction based on graph neural
[107] F. Scarselli, M. Gori, A. C. Tsoi, M. Hagenbuchner, and G. Mon-                     networks," in Proc. of NeurIPS, 2018.
        fardini, "Computational capabilities of graph neural networks," IEEE      [136] T. Kawamoto, M. Tsubaki, and T. Obuchi, "Mean-field theory of graph
        Transactions on Neural Networks, vol. 20, no. 1, pp. 81­102, 2008.                neural networks in graph partitioning," in Proc. of NeurIPS, 2018, pp.
                                                                                          4362­4372.
[108] P. Vincent, H. Larochelle, Y. Bengio, and P.-A. Manzagol, "Extracting       [137] D. Xu, Y. Zhu, C. B. Choy, and L. Fei-Fei, "Scene graph generation
        and composing robust features with denoising autoencoders," in Proc.              by iterative message passing," in Proc. of CVPR, vol. 2, 2017.
        of ICML. ACM, 2008, pp. 1096­1103.                                        [138] J. Yang, J. Lu, S. Lee, D. Batra, and D. Parikh, "Graph r-cnn for scene
                                                                                          graph generation," in Proc. of ECCV. Springer, 2018, pp. 690­706.
[109] S. Pan, R. Hu, S.-f. Fung, G. Long, J. Jiang, and C. Zhang, "Learning       [139] Y. Li, W. Ouyang, B. Zhou, J. Shi, C. Zhang, and X. Wang, "Fac-
        graph embedding with adversarial training methods," IEEE Transac-                 torizable net: an efficient subgraph-based framework for scene graph
        tions on Cybernetics, 2019.                                                       generation," in Proc. of ECCV. Springer, 2018, pp. 346­363.
                                                                                  [140] J. Johnson, A. Gupta, and L. Fei-Fei, "Image generation from scene
[110] I. Goodfellow, J. Pouget-Abadie, M. Mirza, B. Xu, D. Warde-Farley,                  graphs," in Proc. of CVPR, 2018.
        S. Ozair, A. Courville, and Y. Bengio, "Generative adversarial nets,"     [141] Y. Wang, Y. Sun, Z. Liu, S. E. Sarma, M. M. Bronstein, and J. M.
        in Proc. of NIPS, 2014, pp. 2672­2680.                                            Solomon, "Dynamic graph cnn for learning on point clouds," ACM
                                                                                          Transactions on Graphics (TOG), 2019.
[111] R. Go´mez-Bombarelli, J. N. Wei, D. Duvenaud, J. M. Herna´ndez-             [142] L. Landrieu and M. Simonovsky, "Large-scale point cloud semantic
        Lobato, B. Sa´nchez-Lengeling, D. Sheberla, J. Aguilera-Iparraguirre,             segmentation with superpoint graphs," in Proc. of CVPR, 2018.
        T. D. Hirzel, R. P. Adams, and A. Aspuru-Guzik, "Automatic chemical       [143] G. Te, W. Hu, A. Zheng, and Z. Guo, "Rgcnn: Regularized graph cnn
        design using a data-driven continuous representation of molecules,"               for point cloud segmentation," in 2018 ACM Multimedia Conference
        ACS central science, vol. 4, no. 2, pp. 268­276, 2018.                            on Multimedia Conference. ACM, 2018, pp. 746­754.
                                                                                  [144] S. Qi, W. Wang, B. Jia, J. Shen, and S.-C. Zhu, "Learning human-object
[112] M. J. Kusner, B. Paige, and J. M. Herna´ndez-Lobato, "Grammar                       interactions by graph parsing neural networks," in Proc. of ECCV.
        variational autoencoder," in Proc. of ICML, 2017.                                 Springer, 2018, pp. 401­417.
                                                                                  [145] V. G. Satorras and J. B. Estrach, "Few-shot learning with graph neural
[113] H. Dai, Y. Tian, B. Dai, S. Skiena, and L. Song, "Syntax-directed                   networks," in Proc. of ICLR, 2018.
        variational autoencoder for molecule generation," in Proc. of ICLR,       [146] M. Guo, E. Chou, D.-A. Huang, S. Song, S. Yeung, and L. Fei-Fei,
        2018.                                                                             "Neural graph matching networks for fewshot 3d action recognition,"
                                                                                          in Proc. of ECCV. Springer, 2018, pp. 673­689.
[114] M. Schlichtkrull, T. N. Kipf, P. Bloem, R. van den Berg, I. Titov,          [147] L. Liu, T. Zhou, G. Long, J. Jiang, L. Yao, and C. Zhang, "Prototype
        and M. Welling, "Modeling relational data with graph convolutional                propagation networks (ppn) for weakly-supervised few-shot learning
        networks," in ESWC. Springer, 2018, pp. 593­607.                                  on category graph," in Proc. of IJCAI, 2019.

[115] I. Gulrajani, F. Ahmed, M. Arjovsky, V. Dumoulin, and A. C. Courville,
        "Improved training of wasserstein gans," in Proc. of NIPS, 2017, pp.
        5767­5777.

[116] M. Arjovsky, S. Chintala, and L. Bottou, "Wasserstein gan," arXiv
        preprint arXiv:1701.07875, 2017.

[117] P. Sen, G. Namata, M. Bilgic, L. Getoor, B. Galligher, and T. Eliassi-
        Rad, "Collective classification in network data," AI magazine, vol. 29,
        no. 3, p. 93, 2008.

[118] J. Tang, J. Zhang, L. Yao, J. Li, L. Zhang, and Z. Su, "Arnetminer:
        extraction and mining of academic social networks," in Proc. of KDD.
        ACM, 2008, pp. 990­998.

[119] M. Zitnik and J. Leskovec, "Predicting multicellular function through
        multi-layer tissue networks," Bioinformatics, vol. 33, no. 14, pp. i190­
        i198, 2017.

[120] N. Wale, I. A. Watson, and G. Karypis, "Comparison of descriptor
        spaces for chemical compound retrieval and classification," Knowledge
        and Information Systems, vol. 14, no. 3, pp. 347­375, 2008.

[121] A. K. Debnath, R. L. Lopez de Compadre, G. Debnath, A. J. Shuster-
        man, and C. Hansch, "Structure-activity relationship of mutagenic aro-
        matic and heteroaromatic nitro compounds. correlation with molecular

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                                    21

[148] X. Qi, R. Liao, J. Jia, S. Fidler, and R. Urtasun, "3d graph neural                             APPENDIX
        networks for rgbd semantic segmentation," in Proc. of CVPR, 2017,
        pp. 5199­5208.                                                           A. Data Set

[149] L. Yi, H. Su, X. Guo, and L. J. Guibas, "Syncspeccnn: Synchronized         Citation Networks consist of papers, authors, and their re-
        spectral cnn for 3d shape segmentation." in Proc. of CVPR, 2017, pp.     lationships such as citations, authorship, and co-authorship.
        6584­6592.                                                               Although citation networks are directed graphs, they are often
                                                                                 treated as undirected graphs in evaluating model performance
[150] X. Chen, L.-J. Li, L. Fei-Fei, and A. Gupta, "Iterative visual reasoning   with respect to node classification, link prediction, and node
        beyond convolutions," in Proc. of CVPR, 2018.                            clustering tasks. There are three popular data sets for paper-
                                                                                 citation networks, Cora, Citeseer and Pubmed. The Cora data
[151] M. Narasimhan, S. Lazebnik, and A. Schwing, "Out of the box:               set contains 2708 machine learning publications grouped into
        Reasoning with graph convolution nets for factual visual question        seven classes. The Citeseer data set contains 3327 scientific
        answering," in Proc. of NeurIPS, 2018, pp. 2655­2666.                    papers grouped into six classes. Each paper in Cora and
                                                                                 Citeseer is represented by a one-hot vector indicating the
[152] D. Marcheggiani and I. Titov, "Encoding sentences with graph con-          presence or absence of a word from a dictionary. The Pubmed
        volutional networks for semantic role labeling," in Proc. of EMNLP,      data set contains 19717 diabetes-related publications. Each
        2017, pp. 1506­1515.                                                     paper in Pubmed is represented by a term frequency-inverse
                                                                                 document frequency (TF-IDF) vector. Furthermore, DBLP is
[153] J. Bastings, I. Titov, W. Aziz, D. Marcheggiani, and K. Sima'an, "Graph    a large citation data set with millions of papers and authors
        convolutional encoders for syntax-aware neural machine translation,"     which are collected from computer science bibliographies. The
        in Proc. of EMNLP, 2017, pp. 1957­1967.                                  raw data set of DBLP can be found on https://dblp.uni-trier.de.
                                                                                 A processed version of the DBLP paper-citation network is
[154] D. Marcheggiani, J. Bastings, and I. Titov, "Exploiting semantics in       updated continuously by https://aminer.org/citation.
        neural machine translation with graph convolutional networks," in Proc.
        of NAACL, 2018.                                                          TABLE VII: Reported experimental results for node clas-
                                                                                 sification on five frequently used data sets. Cora, Citeseer,
[155] L. Song, Y. Zhang, Z. Wang, and D. Gildea, "A graph-to-sequence            and Pubmed are evaluated by classification accuracy. PPI and
        model for amr-to-text generation," in Proc. of ACL, 2018.                Reddit are evaluated by micro-averaged F1 score.

[156] D. Beck, G. Haffari, and T. Cohn, "Graph-to-sequence learning using        Method               Cora   Citeseer  Pubmed  PPI    Reddit
        gated graph neural networks," in Proc. of ACL, 2018.
                                                                                 SSE (2018)           -      -         -       83.60  -
[157] D. D. Johnson, "Learning graphical state transitions," in Proc. of ICLR,   GCN (2016)           81.50  70.30     79.00   -      -
        2016.                                                                    Cayleynets (2017)    81.90  -         -       -      -
                                                                                 DualGCN (2018)       83.50  72.60     80.00   -      -
[158] B. Chen, L. Sun, and X. Han, "Sequence-to-action: End-to-end seman-        GraphSage (2017)     -      -         -       61.20  95.40
        tic graph generation for semantic parsing," in Proc. of ACL, 2018, pp.   GAT (2017)           83.00  72.50     79.00   97.30  -
        766­777.                                                                 MoNet (2017)         81.69  -         78.81   -      -
                                                                                 LGCN (2018)          83.30  73.00     79.50   77.20  -
[159] H. Yao, F. Wu, J. Ke, X. Tang, Y. Jia, S. Lu, P. Gong, J. Ye, and          GAAN (2018)          -      -         -       98.71  96.83
        Z. Li, "Deep multi-view spatial-temporal network for taxi demand         FastGCN (2018)       -      -         -       -      93.70
        prediction," in Proc. of AAAI, 2018, pp. 2588­2595.                      StoGCN (2018)        82.00  70.90     78.70   97.80  96.30
                                                                                 Huang et al. (2018)  -      -         -       -      96.27
[160] J. Tang, M. Qu, M. Wang, M. Zhang, J. Yan, and Q. Mei, "Line: Large-       GeniePath (2019)     -      -         78.50   97.90  -
        scale information network embedding," in WWW, 2015, pp. 1067­1077.       DGI (2018)           82.30  71.80     76.80   63.80  94.00
                                                                                 Cluster-GCN (2019)   -      -         -       99.36  96.60
[161] R. van den Berg, T. N. Kipf, and M. Welling, "Graph convolutional
        matrix completion," stat, vol. 1050, p. 7, 2017.                         Biochemical Graphs Chemical molecules and compounds can
                                                                                 be represented by chemical graphs with atoms as nodes and
[162] R. Ying, R. He, K. Chen, P. Eksombatchai, W. L. Hamilton, and              chemical bonds as edges. This category of graphs is often used
        J. Leskovec, "Graph convolutional neural networks for web-scale          to evaluate graph classification performance. The NCI-1 and
        recommender systems," in Proc. of KDD. ACM, 2018, pp. 974­983.           NCI-9 data set contain 4110 and 4127 chemical compounds
                                                                                 respectively, labeled as to whether they are active to hinder
[163] F. Monti, M. Bronstein, and X. Bresson, "Geometric matrix completion       the growth of human cancer cell lines. The MUTAG data set
        with recurrent multi-graph neural networks," in Proc. of NIPS, 2017,     contains 188 nitro compounds, labeled as to whether they are
        pp. 3697­3707.                                                           aromatic or heteroaromatic. The D&D and PROTEIN data
                                                                                 set represent proteins as graphs, labeled as to whether they
[164] A. Fout, J. Byrd, B. Shariat, and A. Ben-Hur, "Protein interface           are enzymes or non-enzymes. The PTC data set consists of
        prediction using graph convolutional networks," in Proc. of NIPS, 2017,  344 chemical compounds, labeled as to whether they are
        pp. 6530­6539.                                                           carcinogenic for male and female rats. The QM9 data set
                                                                                 records 13 physical properties of 133885 molecules with up
[165] J. You, B. Liu, R. Ying, V. Pande, and J. Leskovec, "Graph convolu-        to 9 heavy atoms. The Alchemy data set records 12 quantum
        tional policy network for goal-directed molecular graph generation," in  mechanical properties of 119487 molecules comprising up to
        Proc. of NeurIPS, 2018.

[166] M. Allamanis, M. Brockschmidt, and M. Khademi, "Learning to
        represent programs with graphs," in Proc. of ICLR, 2017.

[167] J. Qiu, J. Tang, H. Ma, Y. Dong, K. Wang, and J. Tang, "Deepinf: Social
        influence prediction with deep learning," in Proc. of KDD. ACM,
        2018, pp. 2110­2119.

[168] D. Zu¨gner, A. Akbarnejad, and S. Gu¨nnemann, "Adversarial attacks on
        neural networks for graph data," in Proc. of KDD. ACM, 2018, pp.
        2847­2856.

[169] E. Choi, M. T. Bahadori, L. Song, W. F. Stewart, and J. Sun, "Gram:
        graph-based attention model for healthcare representation learning," in
        Proc. of KDD. ACM, 2017, pp. 787­795.

[170] E. Choi, C. Xiao, W. Stewart, and J. Sun, "Mime: Multilevel medical
        embedding of electronic health records for predictive healthcare," in
        Proc. of NeurIPS, 2018, pp. 4548­4558.

[171] J. Kawahara, C. J. Brown, S. P. Miller, B. G. Booth, V. Chau, R. E.
        Grunau, J. G. Zwicker, and G. Hamarneh, "Brainnetcnn: convolutional
        neural networks for brain networks; towards predicting neurodevelop-
        ment," NeuroImage, vol. 146, pp. 1038­1049, 2017.

[172] T. H. Nguyen and R. Grishman, "Graph convolutional networks with
        argument-aware pooling for event detection," in Proc. of AAAI, 2018,
        pp. 5900­5907.

[173] Z. Li, Q. Chen, and V. Koltun, "Combinatorial optimization with graph
        convolutional networks and guided tree search," in Proc. of NeurIPS,
        2018, pp. 536­545.

[174] K. He, X. Zhang, S. Ren, and J. Sun, "Deep residual learning for image
        recognition," in Proc. of CVPR, 2016, pp. 770­778.

---
JOURNAL OF LATEX CLASS FILES, VOL. XX, NO. XX, AUGUST 2019                                                                22

TABLE VIII: A Summary of Open-source Implementations

Model                  Framework                            Github Link

GGNN (2015)            torch                                https://github.com/yujiali/ggnn
SSE (2018)             c                                    https://github.com/Hanjun-Dai/steady state embedding
ChebNet (2016)         tensorflow                           https://github.com/mdeff/cnn graph
GCN (2017)             tensorflow                           https://github.com/tkipf/gcn
CayleyNet (2017)       tensorflow                           https://github.com/amoliu/CayleyNet.
DualGCN (2018)         theano                               https://github.com/ZhuangCY/DGCN
GraphSage (2017)       tensorflow                           https://github.com/williamleif/GraphSAGE
GAT (2017)             tensorflow                           https://github.com/PetarV-/GAT
LGCN (2018)            tensorflow                           https://github.com/divelab/lgcn/
PGC-DGCNN (2018)       pytorch                              https://github.com/dinhinfotech/PGC-DGCNN
FastGCN (2018)         tensorflow                           https://github.com/matenure/FastGCN
StoGCN (2018)          tensorflow                           https://github.com/thu-ml/stochastic gcn
DGCNN (2018)           torch                                https://github.com/muhanzhang/DGCNN
DiffPool (2018)        pytorch                              https://github.com/RexYing/diffpool
DGI (2019)             pytorch                              https://github.com/PetarV-/DGI
GIN (2019)             pytorch                              https://github.com/weihua916/powerful-gnns
Cluster-GCN (2019)     pytorch                              https://github.com/benedekrozemberczki/ClusterGCN
DNGR (2016)            matlab                               https://github.com/ShelsonCao/DNGR
SDNE (2016)            tensorflow                           https://github.com/suanrong/SDNE
GAE (2016)             tensorflow                           https://github.com/limaosen0/Variational-Graph-Auto-Encoders
ARVGA (2018)           tensorflow                           https://github.com/Ruiqi-Hu/ARGA
DRNE (2016)            tensorflow                           https://github.com/tadpole/DRNE
GraphRNN (2018)        tensorflow                           https://github.com/snap-stanford/GraphRNN
MolGAN (2018)          tensorflow                           https://github.com/nicola-decao/MolGAN
NetGAN (2018)          tensorflow                           https://github.com/danielzuegner/netgan
GCRN (2016)            tensorflow                           https://github.com/youngjoo-epfl/gconvRNN
DCRNN (2018)           tensorflow                           https://github.com/liyaguang/DCRNN
Structural RNN (2016)  theano                               https://github.com/asheshjain399/RNNexp
CGCN (2017)            tensorflow                           https://github.com/VeritasYin/STGCN IJCAI-18
ST-GCN (2018)          pytorch                              https://github.com/yysijie/st-gcn
GraphWaveNet (2019)    pytorch                              https://github.com/nnzhan/Graph-WaveNet
ASTGCN (2019)          mxnet                                https://github.com/Davidham3/ASTGCN

14 heavy atoms. Another important data set is the Protein-       B. Reported Experimental Results for Node Classification
Protein Interaction network (PPI). It contains 24 biological        A summarization of experimental results of methods which
graphs with nodes represented by proteins and edges repre-
sented by the interactions between proteins. In PPI, each graph  follow a standard train/valid/test split is given in Table VII.
is associated with one human tissue. Each node is labeled with
its biological states.                                           C. Open-source Implementations
                                                                    Here we summarize the open-source implementations of
Social Networks are formed by user interactions from online
services such as BlogCatalog and Reddit. The BlogCatalog         graph neural networks reviewed in the survey. We provide the
data set is a social network which consists of bloggers and      hyperlinks of the source codes of the GNN models in table
their social relationships. The classes of bloggers represent    VIII.
their personal interests. The Reddit data set is an undirected
graph formed by posts collected from the Reddit discussion
forum. Two posts are linked if they contain comments by the
same user. Each post has a label indicating the community to
which it belongs.

Others There are several other data sets worth mentioning.
The MNIST data set contains 70000 images of size 28 × 28
labeled with ten digits. An MNINST image is converted to a
graph by constructing an 8-nearest-neighbors graph based on
its pixel locations. The METR-LA is a spatial-temporal graph
data set. It contains four months of traffic data collected by
207 sensors on the highways of Los Angeles County. The
adjacency matrix of the graph is computed by the sensor
network distance with a Gaussian threshold. The NELL data
set is a knowledge graph obtained from the Never-Ending
Language Learning project. It consists of facts represented by
a triplet which involves two entities and their relation.

---
