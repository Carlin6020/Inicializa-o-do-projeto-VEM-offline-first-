import os
import unittest
import io
import shutil
import app

class FileKeepTestCase(unittest.TestCase):
    def setUp(self):
        """Arrange: Set up a dedicated test database and temporary uploads directory."""
        self.test_db = os.path.join(app.BASE_DIR, "test_database.db")
        self.test_uploads = os.path.join(app.BASE_DIR, "test_uploads")
        
        # Patch app configurations dynamically
        app.DATABASE_PATH = self.test_db
        app.app.config["UPLOAD_FOLDER"] = self.test_uploads
        
        # Re-initialize the schema on the test database
        app.init_db()
        os.makedirs(self.test_uploads, exist_ok=True)
        
        self.client = app.app.test_client()

    def tearDown(self):
        """Clean up the test artifacts from the local disk."""
        try:
            if os.path.exists(self.test_db):
                os.remove(self.test_db)
        except Exception as e:
            print(f"⚠️ Cleanup warning (db): {e}")
            
        try:
            if os.path.exists(self.test_uploads):
                shutil.rmtree(self.test_uploads, ignore_errors=True)
        except Exception as e:
            print(f"⚠️ Cleanup warning (uploads): {e}")

    def test_upload_file(self):
        """Test uploading a file with custom metadata (Arrange, Act, Assert)."""
        # Arrange
        data = {
            "file": (io.BytesIO(b"dummy pdf content"), "documento.pdf"),
            "nome_customizado": "Meu PDF Custom",
            "categoria": "Trabalho",
            "descricao": "Documentacao de teste"
        }
        
        # Act
        res = self.client.post("/api/arquivos", data=data, content_type="multipart/form-data")
        
        # Assert
        self.assertEqual(res.status_code, 201)
        res_data = res.get_json()
        self.assertEqual(res_data["nome_original"], "documento.pdf")
        self.assertEqual(res_data["nome_customizado"], "Meu PDF Custom")
        self.assertEqual(res_data["categoria"], "Trabalho")
        self.assertEqual(res_data["extensao"], ".pdf")
        self.assertTrue(len(os.listdir(self.test_uploads)) == 1)

    def test_list_files(self):
        """Test listing files index from the database (Arrange, Act, Assert)."""
        # Arrange - Upload one test file
        data = {
            "file": (io.BytesIO(b"data"), "estudo.txt"),
            "nome_customizado": "Resumo",
            "categoria": "Estudos",
            "descricao": ""
        }
        self.client.post("/api/arquivos", data=data, content_type="multipart/form-data")
        
        # Act
        res = self.client.get("/api/arquivos")
        
        # Assert
        self.assertEqual(res.status_code, 200)
        res_data = res.get_json()
        self.assertEqual(len(res_data), 1)
        self.assertEqual(res_data[0]["nome_customizado"], "Resumo")
        self.assertEqual(res_data[0]["categoria"], "Estudos")

    def test_delete_file(self):
        """Test deleting metadata and physical files from local storage (Arrange, Act, Assert)."""
        # Arrange - Upload a file to get its unique ID
        data = {
            "file": (io.BytesIO(b"finances"), "recibo.png"),
            "nome_customizado": "Recibo Taxi",
            "categoria": "Finanças",
            "descricao": ""
        }
        res_upload = self.client.post("/api/arquivos", data=data, content_type="multipart/form-data")
        file_id = res_upload.get_json()["id"]
        self.assertTrue(len(os.listdir(self.test_uploads)) == 1)
        
        # Act - Delete the record
        res_delete = self.client.delete(f"/api/arquivos/{file_id}")
        
        # Assert
        self.assertEqual(res_delete.status_code, 200)
        self.assertEqual(res_delete.get_json()["status"], "success")
        self.assertTrue(len(os.listdir(self.test_uploads)) == 0)

    def test_invalid_category(self):
        """Test uploading a file with an invalid category (Arrange, Act, Assert)."""
        # Arrange
        data = {
            "file": (io.BytesIO(b"content"), "test.doc"),
            "nome_customizado": "Doc Test",
            "categoria": "Outro",  # Invalid category
            "descricao": ""
        }
        
        # Act
        res = self.client.post("/api/arquivos", data=data, content_type="multipart/form-data")
        
        # Assert
        self.assertEqual(res.status_code, 400)
        self.assertIn("Categoria inválida", res.get_json()["error"])

if __name__ == "__main__":
    unittest.main()
