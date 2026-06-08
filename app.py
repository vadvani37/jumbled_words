from flask import Flask,render_template,request,redirect,flash
from pymongo.mongo_client import MongoClient
from bson import ObjectId
from string import digits
from random import shuffle
from dotenv import load_dotenv

import os
app=Flask(__name__)
load_dotenv()
uri=os.getenv('MONGOCLIENT_URI')
app.secret_key = os.getenv('SECRET_KEY')
client = MongoClient(uri,serverSelectionTimeoutMS=5000)
try:
    client.server_info()
    print("MongoDB Connected")
except Exception as e:
    print('MongoDB Connection Issue\n',e)
db=client['jumbledwords']
@app.route('/',methods=['GET','POST'])
def index():
    if request.method=='GET':
        return render_template('index.html')
    if request.method=='POST':
        x=request.form['word']
        if x!='' and x.isalpha():
            db.words.insert_one({'word':x.lower()})
        else:
            flash('Invalid word inputted. Please enter a valid word.')
    return redirect('/')

@app.route('/play',methods=['GET','POST'])
def play():
    if request.method=='GET':
        global words
        words=list(db.words.aggregate([{'$sample':{'size':5}}]))
        dict_words={}
        for i in words:
            temp=list(i['word'])
            shuffle(temp)
            dict_words[i['_id']]=''.join(list(temp))
        print(words)
        return render_template('play.html',dict=dict_words)
    if request.method=='POST':
        q_a=[]
        ci=0
        for i in words:
            curr_ans=request.form[str(i['_id'])]
            ans=i['word']
            print(curr_ans,ans)
            if curr_ans==ans:
                q_a.append(['CORRECT',curr_ans.upper(),ans.upper()])
                ci+=1
            else:
                q_a.append(['INCORRECT',curr_ans.upper(),ans.upper()])
        cis=f'{ci}/5'
        print(q_a)
        return render_template('answers.html',q_a=q_a,cis=cis)
# app.run()
