import sqlite3
from fastapi import FastAPI, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import Optional
import uvicorn

app = FastAPI(title="Recipe API", description="A FastAPI application for managing recipes", version="1.0.0")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)

# Mount static files
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_index():
    return FileResponse('static/index.html')


@app.get("/api/recipes")
def recipes(page: int = Query(0), limit: int = Query(12)):
    try:
        print(f"API called with page={page}, limit={limit}")
        offset = page * limit  # Fixed pagination calculation
        connection = sqlite3.connect("day2securin.db")
        cursor = connection.cursor()
        cursor.execute(f'Select DISTINCT * from Menu2 order by id , rating desc limit {limit} offset {offset}')
        result = cursor.fetchall()
        print(f"Found {len(result)} recipes")
        response = {}
        response["page"] = page
        response["limit"] = limit
        response["total"] = len(result)
        data = []
        for i in result:
            innerJson = {}
            innerJson["id"] = i[0]
            innerJson["title"] = i[2]
            innerJson["cusine"] = i[1]
            innerJson["rating"] = i[3]
            innerJson["prep_time"] = i[4]
            innerJson["cook_time"] = i[5]
            innerJson["total_time"] = i[6]
            innerJson["description"] = i[7]
            innerJson["nutrients"] = i[8]
            innerJson["serves"] = i[9]
            data.append(innerJson)
        response["data"] = data
        connection.close()
        print("API response prepared successfully")
        return response
    except Exception as e:
        print(f"API Error: {e}")
        connection.close()
        return {"error": str(e), "data": []}


@app.get("/api/fullDetails")
def fulldetails(id: int = Query(...)):
    connection = sqlite3.connect("day2securin.db")  # Fixed database name to match
    cursor = connection.cursor()
    cursor.execute(f'Select DISTINCT * from Menu2 where id={id}')
    result = cursor.fetchone()
    if not result:
        return {"error": "Recipe not found"}
    innerJson = {}
    innerJson["id"] = result[0]
    innerJson["title"] = result[2]
    innerJson["cusine"] = result[1]
    innerJson["rating"] = result[3]
    innerJson["prep_time"] = result[4]
    innerJson["cook_time"] = result[5]
    innerJson["total_time"] = result[6]
    innerJson["description"] = result[7]
    innerJson["nutrients"] = result[8]
    innerJson["serves"] = result[9]
    print(innerJson)
    connection.close()
    return innerJson



@app.get("/api/recipes/search")
def search(
    title: Optional[str] = Query(None),
    cusine: Optional[str] = Query(None),
    total_time: Optional[int] = Query(None),
    rating: Optional[float] = Query(None)
):
    try:
        print(f"Search params: title={title}, cusine={cusine}, total_time={total_time}, rating={rating}")
        connection = sqlite3.connect("day2securin.db")
        cursor = connection.cursor()
        
        # Check if all parameters are None or empty
        if not any([title, cusine, total_time, rating]):
            return {"status": 400, "msg": "At least one search parameter required!"}
        
        # Build the WHERE clause dynamically - only include non-empty parameters
        conditions = []
        params = []
        
        if title and title.strip():
            conditions.append("title LIKE ?")
            params.append(f"%{title}%")
            
        if cusine and cusine.strip():
            conditions.append("cusine LIKE ?")
            params.append(f"%{cusine}%")
            
        if rating is not None:
            conditions.append("rating = ?")
            params.append(rating)
            
        if total_time is not None:
            conditions.append("total_time = ?")
            params.append(total_time)
        
        if not conditions:
            return {"status": 400, "msg": "No valid search parameters provided!"}
        
        where_clause = " AND ".join(conditions)
        query = f"SELECT DISTINCT * FROM Menu2 WHERE {where_clause}"
        
        print(f"SQL Query: {query}")
        print(f"Parameters: {params}")
        
        cursor.execute(query, params)
        result = cursor.fetchall()
        
        print(f"Found {len(result)} recipes")
        
        data = []
        for i in result:
            innerJson = {
                "id": i[0],
                "cusine": i[1],
                "title": i[2],
                "rating": i[3],
                "prep_time": i[4],
                "cook_time": i[5],
                "total_time": i[6],
                "description": i[7],
                "nutrients": i[8],
                "serves": i[9]
            }
            data.append(innerJson)
        
        response = {"data": data}
        connection.close()
        return response
        
    except Exception as e:
        print(f"Search Error: {e}")
        if 'connection' in locals():
            connection.close()
        return {"error": str(e), "data": []}

if __name__ == '__main__':
    uvicorn.run("main:app", host='0.0.0.0', port=8000, reload=True)
