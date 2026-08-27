import PyPDF2 #Library that reads many standard PDFs.
import chromadb
from sentence_transformers import SentenceTransformer
import ollama
from tkinter import *
import threading

def submit(): #Add to the top of the main project code
    userQuestion = questionEntry.get()
    questionEntry.delete(0, END)
    submitButton.config(state=DISABLED)
    #Add the user query processing code here.
    responseBox.insert(END, "Generating response...\n")
    thread = threading.Thread(target=generateResponse, args=(userQuestion,))
    thread.start()

def clearInput():
    questionEntry.delete(0,END)

stModel = SentenceTransformer("sentence-transformers/all-MiniLM-L6-v2")

client = chromadb.Client()
collection = client.create_collection(name="google_privacy_policy")


#pip commands: pip install PyPDF2, pip install langchain, pip install -U langchain-text-splitters, pip install chromadb, pip install -U sentence-transformers

#Home-made chunking method designed to split text into chunks of size "chunkSize" characters, basic splitting
#Replacement for langchain recursive text splitter.
def splitText(text, chunkSize):
    chunks = []
    for i in range(0, len(text), chunkSize):
        chunk = text[i:i + chunkSize]
        chunks.append(chunk)
    return chunks

def readFileContents(fileName):
    try:
        text = ""
        file = open(fileName, "rb") #Opens the file according to name.
        pyReader = PyPDF2.PdfReader(file)
        for i in range(0,len(pyReader.pages), 1):
            currPage = pyReader.pages[i]
            #[pageVarName].extract_text() - reads text from the file by page.
            text += currPage.extract_text()
        #print(f"Page count: {len(pyReader.pages)}") #print # of pages read.
        chunks = splitText(text, 500)
        #print(len(chunks)) #Display the # of chunks created.
##        for j, _ in enumerate(chunks):
##            print(f"This is chunk {j}'s contents: {chunks[j]}")
##            print() - Use this for loop to display the contents behind each chunk.
        return chunks
    except Exception as e:
        print(f"File error: {e}")
        return []

def createCollection(chunksList, sourceName):
    idList = [] #Stores a list of custom-created ids associated with each chunk.
    metadata = [] #Don't have concrete metadata yet, decided to mention source instead.

    for j in range(0, len(chunksList), 1):
        idConstruct = f"{sourceName}_doc{j}" #Create custom id's using loop variable.
        idList.append(idConstruct)

    for _ in range(0, len(chunksList), 1):
        dictItemMetadata = {"source" : sourceName}
        metadata.append(dictItemMetadata)
        
    textEmbeddings = stModel.encode(chunksList)

    #Adding the chunks to database along with metadata and ids.
    collection.add(
        documents=chunksList,
        embeddings=textEmbeddings.tolist(),
        metadatas=metadata,
        ids=idList
    )

def getAnswerOllama(userQuestion, retrievedChunks):
        
    #Join the chunks back together into the source document and include citations (where the model got info from).
    context = ""
    for chunk in retrievedChunks:
        context += f"{chunk}\n\n"
    
    prompt = f"""
        You are a knowledge assistant. Answer the user's question using only the
        information provided in the context below. If the context doesn't have
        enough information to answer the quetstion, simply say that you don't have
        enough information to answer it.
        Context: {context}
        User question: {userQuestion}"""
    response = ollama.chat(
        model = "llama3.2",
        messages=[{
            "role" : "user",
            "content" : prompt
        }]
    )

    return response["message"]["content"]
    

def retrieveChunks(userQuery):
    queryEmbedding = stModel.encode(userQuery)
    results = collection.query(
        query_embeddings = queryEmbedding.tolist(),
        n_results = 6,
        include=["documents", "distances", "embeddings", "metadatas"]
    )
    #Distances are measured to prevent the model from hallucinating or answering
    #questions that don't have enough info. From below testing, it was discovered
    #that distances greater than 1 (measured between 0-1) are associated with questions
    #that cannot be answered using the source document.
    bestDistance = results["distances"][0][0]
    #for document, distance in zip(results["documents"][0], results["distances"][0]):
    #    print(f"Document: {document}\nDistance: {distance}\n")
    if bestDistance >= 1.0:
        return "I cannot answer the question due to a lack of information in source document."
    retrievedChunks = results["documents"][0]
    metadata = results["metadatas"][0]
    answer = getAnswerOllama(userQuery, retrievedChunks)

    #We're using the program to add sources manually so the model doesn't have to worry about it.
    #Useful if we have multiple documents that need to be cited when information is drawn.
    sources = set()
    for data in metadata:
        sources.add(data["source"])
    response = answer + "\n\nSources:\n"
    for source in sources:
        response += "- "+source+"\n"
    return response

def generateResponse(userQuestion):
    answer = retrieveChunks(userQuestion)
    window.after(0, lambda: responseBox.insert(END, answer))
    responseBox.see(END)
    responseBox.insert(END, "\n\n----------------------------------\n\n")
    submitButton.config(state=NORMAL)


createCollection(readFileContents("google_PrivacyPolicy.pdf"), "Google Privacy Policy")
createCollection(readFileContents("google_2025EnvironmentalReport.pdf"), "Google 2025 Environmental Report")
createCollection(readFileContents("alphabet_2024AnnualReport.pdf"), "Alphabet 2024 Annual Report")

window = Tk()
window.geometry("800x800")
window.title("FV_Prototype")

window.lift() #Brings UI window to the top.

#Temporarily force the UI window over other windows, but remove it after a small duration to prevent permanent window-forcing.
window.attributes("-topmost", True)
window.after(100, lambda: window.attributes("-topmost", False))

#Converted FV project logo to PhotoImage to use within Tkinter
windowIcon = PhotoImage(file="projectLogo.png")
window.iconphoto(True, windowIcon)

#Uncomment the above 2 lines once you transfer GUI code to main program.

title = Label(window, text="Morrowvia AI Workplace Assistant", font=("Arial",15,"bold"), fg="blue")
title.pack()

projectLogo = PhotoImage(file="projectTestLogo.png").subsample(3,3)
projectLogoImage = Label(window, image=projectLogo)
projectLogoImage.place(x=0,y=0)

questionInstruction = Label(window, text="1) Enter your question in the text box and press 'Submit Query' button to submit.", font=("Arial",13), fg="blue")
questionInstruction.place(x=10,y=200)

responseInstruction = Label(window, text="2) The response generated by the assistant will display below, note that it may take a while.", font=("Arial",13), fg="blue")
responseInstruction.place(x=10,y=330)


#Allow the user to enter a question and process it.
questionEntry = Entry()
questionEntry.config(font=("Arial",10), fg="blue", width=50)
questionEntry.place(x=30,y=250)

submitButton = Button(window, text="Submit Query", command=submit)
submitButton.place(x=400,y=245)

deleteButton = Button(window, text="Clear Text", command=clearInput)
deleteButton.place(x=510,y=245)

#Create a response window for the generated response to be displayed in.
scrollbar = Scrollbar(window)
responseBox = Text(window, font=("Arial",10), wrap=WORD, width=85, height=25, yscrollcommand=scrollbar.set)
scrollbar.config(command=responseBox.yview)

responseBox.place(x=30,y=370)
scrollbar.place(x=10,y=370,height=325)

window.mainloop() #Displays window created above and listens for events (user inputs/actions)



