Note: Please make sure to read the credits at the end of this README, there's a lot of amazing people and technologies
that deserve a shout-out!

**About this project**

The Morrowvia AI Workplace Assistant is a local AI chatbot built to answer questions from source documents using Retrieval
Augmented Generation (RAG) architecture. It allows users to ask questions about a collection of documents and receive
concise, helpful answers from relevant information retrieved from those documents.

The example documents used are Google Privacy Policy, Google 2025 Environmental Report, and Alphabet 2024 Annual Report.

**Why did I build this project?**

I created this program as a prototype for the Forum Ventures Scholarship competition to showcase how AI can be used to help
users in work environments, with one such helpful feature being the basis of this program. It can help people retrieve and
understand information contained in workplace documents efficiently, especially when multiple of such documents are involved.

**Feature Breakdown**

- Reads information from PDF documents using PyPDF2 & splits text down into multiple chunks.
- Text within chunks are converted into vector embeddings using all-MiniLM-L6-v2 Sentence Transformer and stored in ChromaDB.
- Retrieves most-relevant chunks to answer the user's question.
- Uses a locally run LLM, Llama 3.2, from Ollama to generate responses.
- Supports multiple source documents.
- Uses a Tkinter GUI to allow for user interaction; accepts queries and generates responses.

**Technologies Used**

- Python: Main programming language
- PyPDF2: Extract text from documents.
- Sentence Transformers: Used to create vector embeddings.
- ChromaDB: Stores vector embeddings and retrieves relevant chunks.
- Ollama (Llama 3.2): Local LLM used to generate responses.
- Tkinter: Graphical User Interface.

**Requirements & Python Packages**

Must-have: Python 3.11, Ollama, Llama 3.2, Windows OS, and Python packages below (install with the provided 'pip' commands).
- pip install PyPDF2
- pip install chromadb
- pip install sentence-transformers
- pip install ollama

Ollama installation: Make sure Ollama is installed in your device and verify using Command Prompt, then download the Llama
3.2 model using the following command 'ollama pull llama3.2'.

Ensure that all file components remain intact within the project file, then run the python file to access the program.

**Credits**

- PyPDF2
- Ollama
- Sentence Transformers
- ChromaDB

I also referenced multiple tutorial videos & official documentations from the above technologies during the making of 
this project. I would like to thank the developers and creators within the Python and AI communities whose tutorials,
documentation, and educational resources helped me learn the concepts necessary to bring this project to life.

Finally, a shout-out to my teammate for their contributions to the project and for creating the competition pitch deck.




