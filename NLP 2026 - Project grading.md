Scoring method  
As stated in the project page on the laboratory website, you will implement the technique from this article: [https://www.researchgate.net/publication/235344265\_Ant\_Colony\_Algorithm\_for\_the\_Unsupervised\_Word\_Sense\_Disambiguation\_of\_Texts\_Comparison\_and\_Evaluation](https://www.researchgate.net/publication/235344265_Ant_Colony_Algorithm_for_the_Unsupervised_Word_Sense_Disambiguation_of_Texts_Comparison_and_Evaluation)

A grade will be given up to a maximum of 10, and then it will be scaled to the 3 points from the final grade.

The points in the project grade are divided as follows:

* 1p \- correctly running of the program (being able to show the output and metrics that are similar to those in the article)

The other points are taken **strictly on the answers in the code** and not on the code itself (I'll grade each answer on how correct and complete it is, and how much form the task has been solved).

* 1p loading the data corpus. Recommended Corpus: SemEval 2007 coarse-grained English all-words task 7 (but any other corpus can be used)  
* 1p creating the structures needed for the algorithm (e.g. class for ant, for tree nodes, etc.) and the corresponding methods that initialize or update these structures.  
* 1p preprocessing the data from the corpus and building the tree (on whic the ants will "walk").  
* 1p initializations (setting initial values ​​for nodes) setting the correct parameters  
* 1p calculating the ant path (movement probabilities and changing modes between exploration and returning), updating the ant data  
* 1p updating the nodes and edges data  
* 1p calculating the Lesk measure for the return probabilities  
* 1p correct treatment of bridges (addition and deletion)  
* 1p establishing the correct senses for the words, displaying the output and the metrics for evaluating the results

**Questions will be asked for each task. For each question, the student has 30 seconds to answer (a timer will start)**. The grade will be given depending on how the question was answered within the established interval.

Answers to the questions have to always be justified through the code (while the students explain, they have to select the precise corresponding pieces of code that reinforce their explanation).

Full question bank (200 questions across all graded tasks).

---

### Corpus Loading

1. How is the corpus structured and with what method you parsed it?
2. What is the file format of the SemEval 2007 Task 7 corpus and which XML tags mark the ambiguous words?
3. How did you distinguish between content words to be disambiguated and function words in the corpus?
4. How did you handle words that appear in the corpus but have only one possible sense in WordNet?
5. Which Python library did you use to parse the corpus XML and why did you choose it?
6. How are the sense keys in the corpus mapped to WordNet synsets in your code?
7. What is the average degree of polysemy in the SemEval 2007 Task 7 corpus and where does that number come from?
8. How many texts are in the corpus and how does your code handle each one separately?
9. How did you represent a parsed document in memory after loading?
10. What does "coarse-grained" mean in the context of SemEval 2007 Task 7 and how does it affect evaluation?
11. How did you load the gold-standard annotations and in what structure do you store them?
12. What is the difference between the `.xml` data file and the `.key` gold-standard file?
13. How do you identify which word instances in the corpus are to be disambiguated?
14. How did you store or serialize the corpus after loading — in memory, on disk, or both?
15. What preprocessing steps (lowercasing, lemmatization, tokenization) did you apply before building the graph?
16. How does a SemEval sentence element differ from a plain text sentence in the XML schema?
17. Did you use the full corpus or a subset for development, and why?
18. How would your loading code change if you used a different corpus format (e.g., CoNLL, JSON)?
19. How did you verify that the corpus was loaded correctly (e.g., word counts, sense counts)?
20. How did you handle XML encoding issues or special characters in the corpus?
21. How many ambiguous word instances are there in total across all five texts?
22. What Python data class or named tuple did you use to represent a single word instance from the corpus?

---

### Data Structures

23. What attributes does your `Ant` class have and what does each one represent?
24. What is the difference between a `NestNode` and a plain `Node` in your implementation?
25. How did you represent the odour vector — as a list, set, or dictionary, and why?
26. How does your `Edge` class store pheromone information?
27. How is a `Bridge` different from a regular `Edge` in your class hierarchy?
28. How did you represent the two modes of an ant (exploration vs. return) in the `Ant` class?
29. What data structure did you use to store the set of currently alive ants?
30. How does a `Nest` track which ants it has produced?
31. What is the mother nest of an ant and how is it referenced in the `Ant` object?
32. How did you represent enemy nests from the perspective of a given ant?
33. How does your `Node` class track which ants visited it in the current cycle?
34. How did you implement the odour vector of a plain node — as a fixed-size array or a dynamic structure?
35. How did you represent the graph as a whole — adjacency list, adjacency matrix, or a custom structure?
36. How is the lifespan `ω` of an ant represented and decremented in your code?
37. How did you model the energy of a node — as a simple float, a bounded value, or something else?
38. How did you ensure that the graph structure mirrors the text hierarchy (text → sentence → word → sense/nest)?
39. Does your `NestNode` inherit from `Node`? What are the design implications of that choice?
40. How did you represent bridges in the graph — stored in a global list, in the connected nodes, or on the edges themselves?
41. What methods does your `Ant` class expose for updating its state during a cycle?
42. How does your data model handle monosemous words (words with only one sense)?
43. How did you model the graph edges so that both regular edges and bridges can be traversed by the same movement logic?
44. How is the current node of an ant tracked — as an attribute on the ant or as a mapping in the graph?

---

### Preprocessing & Tree Building

45. Walk me through the exact steps your code takes to build the graph from a loaded document.
46. How did you assign node IDs to text, sentence, word, and sense nodes?
47. How are edges between a word node and its sense (nest) nodes created?
48. How are edges between a sentence node and its child word nodes created?
49. What is the root node of your graph and what does it represent?
50. How did you retrieve the list of possible senses for each word from WordNet?
51. How did you build the numerical dictionary that maps each word to a unique integer index for the Lesk measure?
52. How are the definitions of semantically linked senses included in the ExtLesk index?
53. How did you construct the sorted indexed representation of each sense definition?
54. How do you handle multi-word expressions or compound nouns when building the graph?
55. Does the graph structure change between different texts of the corpus, or is one graph shared?
56. Did you build one graph per text or one global graph for the whole corpus, and why?
57. How did you handle punctuation and stop words when building the sense definition vectors?
58. At what point during graph building do you assign the initial energy `E0` to nodes?
59. How did you verify that the built graph is structurally correct (e.g., correct node count, edge count)?
60. What happens in your code if WordNet has no entry for a word in the corpus?
61. Which library (NLTK, spaCy, other) did you use to access WordNet synsets and their definitions?
62. How are the semantic relations (hyponyms, hypernyms, meronyms, etc.) from WordNet used when expanding the sense definition vectors?
63. How many nodes and edges does the graph typically have for one SemEval text?
64. How did you separate the graph-building logic from the corpus-loading logic in your codebase?
65. How do you ensure that the edges in the graph are bidirectional so ants can move in any direction?
66. How do you handle the case where two different words in the text share the same WordNet synset?

---

### Initializations & Parameters

67. What is the value of `E0` you used and how did you determine it?
68. How did you initialize the pheromone on each edge at the start of the simulation?
69. How did you initialize the odour vector of plain nodes at the start of the simulation?
70. What is the initial pheromone value on a bridge when it is first created?
71. How did you set the lifespan `ω` of ants and what effect does varying it have?
72. What are the values of `Ea` and `Emax` you used and what is the relationship between them?
73. What is the evaporation rate `δ` you used and what happens if it is set to 1.0?
74. How did you set the odour vector length `LV` and the deposit rate `δV`?
75. How did you determine the number of cycles `cac` for the simulation?
76. Is the initial energy `E0` the same for nest nodes and plain nodes, and does the paper require them to be equal?
77. What happens if `E0` is set to 0 for all nodes at the start?
78. How did you implement the parameter estimation process for the ACA?
79. Did you use any automated parameter tuning (e.g., simulated annealing over parameters)? If so, show the code.
80. How are the parameters stored and injected into the simulation in your code?
81. What is the effect of increasing `Emax` on the exploration behaviour of ants?
82. How does decreasing `δ` affect convergence speed and why?
83. What would happen to the algorithm if `LV` is set to 1?
84. How did you validate that your parameter values fall within the ranges specified in the paper?
85. Are parameters stored in a configuration file, environment variables, or hardcoded constants?
86. What is the mathematical form of the nest production probability `P(NA)` and where is it implemented in your code?
87. Why is an arctan-based sigmoid used for `P(NA)` rather than a linear function?
88. How does the value of `δV` affect the speed at which plain nodes accumulate odour?

---

### Ant Path Calculation

89. Show me the code that computes the transition probability for an ant standing on a given node.
90. How does the evaluation function `Evalf(N, A)` differ between exploration mode and return mode?
91. How did you normalize the transition probabilities across all neighbouring nodes and edges?
92. What happens in your code when all neighbouring nodes have an evaluation of 0?
93. How did you implement the constraint that an ant cannot immediately cross back through the edge it just used?
94. How does an ant in exploration mode evaluate an edge that already has high pheromone?
95. How does an ant in return mode evaluate an edge that has low pheromone?
96. How did you implement the mode-switch probability `P(return) = E(f) / Emax`?
97. At what point during a cycle does an ant decide to switch from exploration to return mode?
98. Can an ant switch back from return mode to exploration mode? Justify with your implementation.
99. When an ant is in return mode, how does it use the odour vectors of neighbouring nodes to navigate?
100. How did you implement weighted random selection from the transition probability distribution?
101. How does your code handle the edge case where an ant has reached its carrying capacity (`E(f) = Emax`)?
102. How much energy `Ea` does an ant collect when it arrives on a node, and how is the node's energy decremented?
103. Can a node's energy go below 0? How did you handle this boundary condition?
104. How does the ant's own odour vector factor into its navigation decisions in return mode?
105. Show me the exact line(s) in your code where the mode of an ant is updated.
106. Is the movement of all ants within a cycle computed simultaneously or sequentially? Does the order matter for correctness?
107. How did you handle the case where a node has only one valid neighbour (dead-end node)?
108. What is `Evalf(A) = 0` for bridge creation, and why is pheromone ignored at that specific decision point?
109. How much pheromone `θ` does an ant deposit when crossing an edge, and is `θ` the same for exploration and return?
110. How did you implement the energy equilibrium preservation when an ant dies mid-traversal?
111. How does an ant's carried energy accumulate across multiple nodes visited in exploration mode?
112. Show the code path an ant takes from the moment it is born until it returns to its nest.
113. What is the transition probability formula when an ant is adjacent to a potential friend nest?

---

### Updating Nodes & Edges

114. When during the cycle do pheromone updates happen — before ant movements, after, or both?
115. Show me the code that evaporates pheromone on all edges at the end of a cycle.
116. How did you handle pheromone values that would go below 0 after evaporation?
117. How does an ant deposit its odour components on a plain node when it arrives?
118. How do you decide which components of the odour vector are deposited — what does "uniform distribution" mean in your code?
119. When a new odour component is deposited on a node's vector, does it add to or replace an existing component?
120. At what point in the cycle is the energy of nodes updated?
121. How did you verify that the global energy of the system is conserved across cycles?
122. How does a dead ant's carried energy get deposited back into the environment?
123. How does a nest node's energy change when it produces an ant?
124. How does a nest node's energy change when a returning ant arrives and deposits energy?
125. Is there a maximum pheromone cap on an edge? If not, can pheromone grow unboundedly?
126. How did you implement the pheromone deposit formula `ϕ(t+1)(A) = ϕt(A) + θ`?
127. How did you implement the evaporation formula `ϕ(t+1)(A) = ϕt(A) × (1 − δ)`?
128. When is a bridge considered to have collapsed — at exactly 0 pheromone or below a threshold?
129. How did you handle floating-point precision when checking if a bridge's pheromone has reached 0?
130. Can the odour vector of a plain node grow indefinitely, or is it bounded by `LV`?
131. Show me the part of your code where you update the odour vector of a plain node.
132. What is the order of all sub-operations within a single cycle in your implementation?
133. How do you handle the update of a bridge's pheromone — is it treated identically to a regular edge?

---

### Lesk Measure

134. How did you build the integer-index dictionary mapping words in sense definitions to unique integers?
135. How does your ExtLesk implementation differ from the basic Lesk overlap algorithm?
136. Which semantic relations from WordNet do you follow when expanding a sense definition for ExtLesk?
137. How did you represent a sense definition as a sorted list of integers?
138. Which algorithm did you use to compute the overlap between two sorted integer lists and what is its complexity?
139. What is the overall complexity of your ExtLesk implementation and how does it achieve O(m)?
140. How does your ExtLesk function handle the case where one or both definition vectors are empty?
141. How is ExtLesk used during exploration mode versus return mode navigation?
142. How is ExtLesk used to compute the global configuration score `Score(C) = ΣΣ ExtLesk(...)`?
143. Did you cache or precompute ExtLesk scores between sense pairs? Show the relevant code.
144. How does the integer dictionary map words from multi-token definitions to their indices?
145. Did you apply any text normalization (stemming, lemmatization) before indexing definition words?
146. Show me the function that computes the ExtLesk score between two sense vectors.
147. How does the ExtLesk score between two nests influence the decision to build a bridge?
148. In return mode, how does `ExtLesk(V(N), V(fA))` enter the transition probability formula?
149. How did you normalize ExtLesk scores used in transition probability calculations to avoid one dominant term?
150. What is the ExtLesk score between two identical definition vectors — is it 1, the vector length, or something else?
151. How are synset glosses fetched and preprocessed before being added to the index?
152. How did you verify that your ExtLesk implementation produces correct scores on known sense pairs?
153. What happens algorithmically when two senses share no words at all in their extended definitions?

---

### Bridges

154. Under what exact conditions does your code create a bridge between two nests?
155. How is the initial pheromone value of a newly created bridge set?
156. How does bridge traversal differ from regular edge traversal in your graph movement code?
157. When exactly is a bridge removed from the graph during a cycle?
158. Show me the code that checks for and removes collapsed bridges at the start of a cycle.
159. Can multiple bridges exist between the same pair of nests? How does your code handle this?
160. What does the existence of a bridge between two nests imply semantically about those senses?
161. How does an ant follow a bridge back to its home nest — does it always use the bridge or only probabilistically?
162. Can an ant in exploration mode cross a bridge? What does your implementation do in that case?
163. Why is `Evalf(A) = 0` used when an ant decides whether to enter a potential friend nest?
164. How do bridges contribute to the formation of meta-nests and what does a meta-nest represent?
165. How did you ensure that bridges are never created between enemy nests (senses of the same word)?
166. Can a bridge connect a nest to a plain node, or only nest-to-nest? Why?
167. How does pheromone evaporation on bridges work — is the same `δ` used as for regular edges?
168. Is there a theoretical maximum number of bridges that can exist simultaneously? Show your reasoning.
169. How did you test that bridge creation and deletion behave correctly in your implementation?
170. What happens to ants currently traversing a bridge when it collapses mid-cycle?
171. How does repeated use of a bridge by returning ants reinforce it over time?
172. How does the presence of bridges alter the effective topology of the graph during the simulation?
173. How are bridges stored in your graph data structure — as a separate collection or mixed with regular edges?

---

### Sense Selection, Output & Metrics

174. How does your code determine the final sense for each word at the end of the simulation?
175. How did you implement the majority vote strategy and over how many consecutive runs?
176. How did you format your output to be compatible with the SemEval scoring script?
177. What Precision, Recall, and F1 scores did your implementation obtain on SemEval 2007 Task 7?
178. Did you use the official SemEval Perl scoring script or a reimplementation? Why?
179. What is the definition of Precision, Recall, and F1 in the WSD evaluation context?
180. How do you handle words that were not assigned any sense by the algorithm (missing annotations)?
181. How does the global score `Score(C) = ΣΣ ExtLesk(...)` relate to the configuration chosen as final output?
182. How did you track the best configuration seen across all cycles during a single run?
183. What is the first-sense (FS) baseline and how does your implementation compare to it numerically?
184. Why does majority voting improve F1 more substantially for ACA than for GA or SA?
185. In what format did you write the final sense assignments to disk?
186. What does "coarse-grained" evaluation mean and how does it affect the F1 score compared to fine-grained?
187. How did you compute the per-cycle global score to track convergence?
188. Can multiple nests for the same word tie on energy? How does your code break the tie?
189. How would you extend your evaluation to report per-part-of-speech scores (nouns, verbs, adjectives, adverbs)?
190. How does the best-configuration score evolve over cycles — does it monotonically increase?
191. How did you log and display intermediate results (e.g., current best F1, cycle number) during the simulation?
192. How would you use your implementation to disambiguate a new text that was not part of the SemEval corpus?

---

### General & Cross-Cutting

193. What happens when an ant dies, and how did you update the environment?
194. Is there a maximum number of ants a nest can have at a certain moment? Justify with your implementation.
195. Is it possible for all ants to die before all epochs end? If not, explain why. If yes, did you optimize for that case?
196. Can we have multiple ants on the same node? Can you print for a given node all ants that arrived there in a given cycle?
197. What is the overall time complexity of one complete cycle of your ACA implementation?
198. What is swarm intelligence and how does it manifest as emergent behaviour in your implementation?
199. How does energy monopolization by certain nests drive convergence toward a solution?
200. What is the role of stochasticity in the ACA and at how many distinct points in your code does randomness appear?