import pytest
import os
import openpyxl
from src.actions.excel_actions import ExcelActions


@pytest.fixture
def excel_actions():
    return ExcelActions()


@pytest.fixture
def test_excel_path(tmp_path):
    path = str(tmp_path / "test.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws.append(["名称", "数量", "价格"])
    ws.append(["苹果", 10, 5.5])
    ws.append(["香蕉", 20, 3.0])
    ws.append(["橙子", 15, 4.2])
    wb.save(path)
    return path


def test_read_with_headers(excel_actions, test_excel_path):
    result = excel_actions.read(path=test_excel_path, sheet="Sheet1", headers=True)
    assert len(result) == 3
    assert result[0]["名称"] == "苹果"
    assert result[0]["数量"] == 10
    assert result[1]["价格"] == 3.0


def test_read_with_range(excel_actions, test_excel_path):
    result = excel_actions.read(path=test_excel_path, sheet="Sheet1", headers=True, range="A2:C3")
    assert len(result) == 2


def test_cell_read(excel_actions, test_excel_path):
    result = excel_actions.cell_read(path=test_excel_path, sheet="Sheet1", cell="B2")
    assert result == 10


def test_cell_read_by_row_col(excel_actions, test_excel_path):
    result = excel_actions.cell_read(path=test_excel_path, sheet="Sheet1", row=3, column=3)
    assert result == 3.0


def test_write_create_new(excel_actions, tmp_path):
    path = str(tmp_path / "new.xlsx")
    data = [{"姓名": "张三", "年龄": 25}, {"姓名": "李四", "年龄": 30}]
    excel_actions.write(path=path, sheet="人员", data=data, headers=["姓名", "年龄"], mode="create")
    result = excel_actions.read(path=path, sheet="人员", headers=True)
    assert len(result) == 2
    assert result[0]["姓名"] == "张三"


def test_write_append(excel_actions, test_excel_path):
    data = [{"名称": "葡萄", "数量": 8, "价格": 6.0}]
    excel_actions.write(path=test_excel_path, sheet="Sheet1", data=data, mode="append")
    result = excel_actions.read(path=test_excel_path, sheet="Sheet1", headers=True)
    assert len(result) == 4
    assert result[3]["名称"] == "葡萄"


def test_cell_write(excel_actions, tmp_path):
    path = str(tmp_path / "cell_write.xlsx")
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Sheet1"
    ws["A1"] = "old"
    wb.save(path)

    excel_actions.cell_write(path=path, sheet="Sheet1", cell="A1", value="new")
    result = excel_actions.cell_read(path=path, sheet="Sheet1", cell="A1")
    assert result == "new"


def test_get_sheet_names(excel_actions, test_excel_path):
    names = excel_actions.get_sheet_names(path=test_excel_path)
    assert "Sheet1" in names


def test_create_sheet(excel_actions, test_excel_path):
    excel_actions.create_sheet(path=test_excel_path, sheet_name="NewSheet")
    names = excel_actions.get_sheet_names(path=test_excel_path)
    assert "NewSheet" in names
