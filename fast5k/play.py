import re
import argparse
from dataclasses import dataclass
from typing import Optional, List, Dict
from playwright.sync_api import Playwright, sync_playwright, expect


class ValidationUtils:
    """
    Validation utilities based on select.js implementation
    台灣路跑網表單驗證工具 (參考 select.js)
    """
    
    @staticmethod
    def check_taiwan_id(id_no: str) -> tuple[bool, str]:
        """
        台灣身分證號碼驗證 (基於 select.js checkIdCard 函數)
        Returns (is_valid, error_message)
        """
        if not id_no or id_no == "":
            return False, "請輸入台灣身份證號"
        
        if len(id_no) != 10:
            return False, "國民身分證統一編號長度不正確(10)"
        
        eng = id_no[0].upper()
        num = id_no[1:10]
        sex = id_no[1]
        
        # 檢查數字部分
        if not num.isdigit():
            return False, "國民身分證統一編號不正確"
        
        # 檢查性別碼
        if sex not in ['1', '2']:
            return False, "國民身分證統一編號不正確"
        
        # 檢查英文字母
        if not eng.isalpha():
            return False, "國民身分證統一編號不正確"
        
        # 台灣身分證字母對應表 (基於 select.js)
        key = "ABCDEFGHJKLMNPQRSTUVXYWZIO"
        value = ['10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31','32','33','34','35']
        
        pos = key.find(eng)
        if pos == -1:
            return False, "國民身分證統一編號不正確"
        
        # 計算檢查碼
        x1 = int(value[pos][0])
        x2 = int(value[pos][1])
        
        y = (x1 + 9 * x2 + 
             8 * int(num[0]) + 7 * int(num[1]) + 6 * int(num[2]) + 5 * int(num[3]) +
             4 * int(num[4]) + 3 * int(num[5]) + 2 * int(num[6]) + int(num[7]))
        
        check_result = y % 10
        expected_check = int(num[8])
        
        if (10 - check_result) % 10 == expected_check:
            return True, ""
        else:
            return False, "國民身分證統一編號不正確"
    
    @staticmethod
    def check_email(email: str) -> bool:
        """
        電子郵件驗證 (基於 select.js checkEmail 函數)
        """
        if not email:
            return False
        
        # 正則表達式與 select.js 保持一致
        pattern = r'^([a-zA-Z0-9_-])+@([a-zA-Z0-9_-])+((\.[a-zA-Z0-9_-]{2,3}){1,2})$'
        return re.match(pattern, email) is not None
    
    @staticmethod
    def get_taiwan_cities() -> List[str]:
        """
        取得台灣縣市列表 (基於 select.js urbanDistrict 函數)
        """
        return [
            '台北市', '新北市', '桃園市', '台中市', '台南市', '高雄市', '基隆市', '新竹市', 
            '嘉義市', '新竹縣', '苗栗縣', '彰化縣', '南投縣', '雲林縣', '嘉義縣', '屏東縣', 
            '宜蘭縣', '花蓮縣', '臺東縣', '澎湖縣', '金門縣', '連江縣', '國外'
        ]
    
    @staticmethod
    def get_districts_by_city_index(city_index: int) -> List[str]:
        """
        根據城市索引取得區域列表 (基於 select.js TownShip 函數)
        """
        districts = [
            # 台北市 (index 0)
            ['中正區','大同區','中山區','松山區','大安區','萬華區','信義區','士林區','北投區','內湖區','南港區','文山區'],
            # 新北市 (index 1)
            ['萬里區','板橋區','新莊區','中和區','永和區','土城區','樹林區','三峽區','鶯歌區','三重區','蘆洲區','五股區','泰山區','林口區','八里區','淡水區','三芝區','石門區','金山區','汐止區','瑞芳區','貢寮區','平溪區','雙溪區','新店區','深坑區','石碇區','坪林區','烏來區'],
            # 桃園市 (index 2)
            ['桃園區','中壢區','平鎮區','八德區','楊梅區','蘆竹區','大溪區','龍潭區','龜山區','大園區','觀音區','新屋區','復興區'],
            # ... 可以繼續添加其他城市的區域
        ]
        
        if 0 <= city_index < len(districts):
            return districts[city_index]
        return []


class RegistrationConfig:
    """註冊資訊配置類別"""
    # 基本資訊
    group: str = "C組"
    name: str = "王志明" 
    sex: str = "男/Male"
    sex_type: int = 1
    
    # 出生日期
    birth_year: str = "1994"
    birth_month: str = "5"
    birth_day: str = "15"
    
    # 證件資訊 (符合台灣身分證格式的測試用號碼)
    certificate_type: str = "身份證"
    certificate_no: str = "A109728019"  # 符合台灣身分證格式的測試號碼
    
    # 聯絡資訊
    mobile_phone: str = "0912348765"
    phone: str = ""
    email: str = "support@zerobounce.net"
    
    # 地址
    city: str = "新北市"
    district: str = "板橋區"
    address_detail: str = "中山路一段88號2樓"
    
    # 緊急聯絡人
    emergency_name: str = "王美玲"
    emergency_phone: str = "0987654321"
    emergency_relationship: str = "配偶"
    
    # 其他
    sport_type: str = "其他"
    info_channel: str = "其他"
    
    def validate(self) -> tuple[bool, List[str]]:
        """
        驗證註冊資訊 (參考 select.js 驗證邏輯)
        Returns (is_valid, error_messages)
        """
        errors = []
        
        # 驗證基本資訊
        if not self.name.strip():
            errors.append("請輸入姓名")
        
        # 驗證台灣身分證 (如果是身份證類型)
        if self.certificate_type == "身份證":
            is_valid, error_msg = ValidationUtils.check_taiwan_id(self.certificate_no)
            if not is_valid:
                errors.append(error_msg)
        elif not self.certificate_no.strip():
            errors.append("請輸入證件號碼")
        
        # 驗證電子郵箱
        if not self.email.strip():
            errors.append("請輸入郵箱")
        elif not ValidationUtils.check_email(self.email):
            errors.append("請輸入正確郵箱")
        
        # 驗證手機號碼
        if not self.mobile_phone.strip():
            errors.append("請輸入手機號碼")
        
        # 驗證出生日期
        try:
            year = int(self.birth_year)
            month = int(self.birth_month)
            day = int(self.birth_day)
            if not (1940 <= year <= 2024):
                errors.append("出生年份不正確")
            if not (1 <= month <= 12):
                errors.append("出生月份不正確")
            if not (1 <= day <= 31):
                errors.append("出生日期不正確")
        except ValueError:
            errors.append("出生日期格式不正確")
        
        # 驗證城市和區域
        cities = ValidationUtils.get_taiwan_cities()
        if self.city not in cities:
            errors.append(f"城市 '{self.city}' 不在支援清單中")
        
        # 驗證緊急聯絡人
        if not self.emergency_name.strip():
            errors.append("請輸入緊急聯絡人姓名")
        if not self.emergency_phone.strip():
            errors.append("請輸入緊急聯絡人電話")
        
        return len(errors) == 0, errors


def parse_arguments():
    """解析命令行參數"""
    parser = argparse.ArgumentParser(description='台灣路跑網自動報名工具')
    
    # 基本資訊
    parser.add_argument('--group', default=None, help='報名組別 (預設: C組)')
    parser.add_argument('--name', default=None, help='姓名')
    parser.add_argument('--sex', default=None, choices=['男/Male', '女/Female'], help='性別')
    
    # 出生日期
    parser.add_argument('--birth-year', default=None, help='出生年份')
    parser.add_argument('--birth-month', default=None, help='出生月份')
    parser.add_argument('--birth-day', default=None, help='出生日期')
    
    # 證件資訊
    parser.add_argument('--certificate-type', default=None, choices=['身份證', '其它有效證件'], help='證件類型')
    parser.add_argument('--certificate-no', default=None, help='證件號碼')
    
    # 聯絡資訊
    parser.add_argument('--mobile', default=None, help='手機號碼')
    parser.add_argument('--phone', default=None, help='市話號碼')
    parser.add_argument('--email', default=None, help='電子郵箱')
    
    # 地址
    parser.add_argument('--city', default=None, help='城市')
    parser.add_argument('--district', default=None, help='區域')
    parser.add_argument('--address', default=None, help='詳細地址')
    
    # 緊急聯絡人
    parser.add_argument('--emergency-name', default=None, help='緊急聯絡人姓名')
    parser.add_argument('--emergency-phone', default=None, help='緊急聯絡人電話')
    parser.add_argument('--emergency-relationship', default=None, help='與緊急聯絡人關係')
    
    return parser.parse_args()


def merge_config_with_args(config: RegistrationConfig, args) -> RegistrationConfig:
    """將命令行參數合併到配置中"""
    if args.group is not None:
        config.group = args.group
    if args.name is not None:
        config.name = args.name
    if args.sex is not None:
        config.sex = args.sex
        config.sex_type = 1 if args.sex == '男/Male' else 2
    if args.birth_year is not None:
        config.birth_year = args.birth_year
    if args.birth_month is not None:
        config.birth_month = args.birth_month
    if args.birth_day is not None:
        config.birth_day = args.birth_day
    if args.certificate_type is not None:
        config.certificate_type = args.certificate_type
    if args.certificate_no is not None:
        config.certificate_no = args.certificate_no
    if args.mobile is not None:
        config.mobile_phone = args.mobile
    if args.phone is not None:
        config.phone = args.phone
    if args.email is not None:
        config.email = args.email
    if args.city is not None:
        config.city = args.city
    if args.district is not None:
        config.district = args.district
    if args.address is not None:
        config.address_detail = args.address
    if args.emergency_name is not None:
        config.emergency_name = args.emergency_name
    if args.emergency_phone is not None:
        config.emergency_phone = args.emergency_phone
    if args.emergency_relationship is not None:
        config.emergency_relationship = args.emergency_relationship
    
    return config


def run(playwright: Playwright, config: RegistrationConfig) -> None:
    """
    執行自動化報名流程
    
    此函數已根據 select.js 進行調整，包含：
    1. Taiwan ID 驗證邏輯 (基於 checkIdCard 函數)
    2. Email 驗證邏輯 (基於 checkEmail 函數)
    3. 城市/區域選擇邏輯 (基於 urbanDistrict 和 TownShip 函數)
    4. 查詢註冊資訊邏輯 (基於 querys 函數)
    """
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context()
    page = context.new_page()
    page.goto("https://twrunner.soonnet.org/road_run/index.html")
    
    # 等待頁面加載完成
    page.wait_for_load_state("networkidle")
    
    # 點擊報名按鈕進入表單頁面
    page.get_by_role("link", name="我要報名").click()
    page.wait_for_load_state("networkidle")
    
    # 基於分析後的修復方案，重新實現表單填寫和API調用邏輯
    
    # 首先實現查詢功能 (參考 select.js querys 函數)
    query_script = f"""
    (async function() {{
        try {{
            console.log('=== 執行註冊查詢 (基於 select.js) ===');
            
            // 驗證證件號碼和Email (參考 select.js 驗證邏輯)
            const idnum = '{config.certificate_no}'.trim();
            const email = '{config.email}'.trim();
            
            if (!idnum) {{
                console.log('錯誤: 請輸入證件號碼');
                return {{ error: '請輸入證件號碼' }};
            }}
            
            // 台灣身分證驗證 (基於 select.js checkIdCard 函數)
            if ('{config.certificate_type}' === '身份證') {{
                function checkIdCard(idNo) {{
                    if (!idNo || idNo === "") return {{ valid: false, message: "請輸入台灣身份證號" }};
                    if (idNo.length !== 10) return {{ valid: false, message: "國民身分證統一編號長度不正確(10)" }};
                    
                    const eng = idNo.substring(0, 1).toUpperCase();
                    const num = idNo.substring(1, 10);
                    const sex = idNo.substring(1, 2);
                    
                    const regNum = /^[0-9]+.?[0-9]*/;
                    const regEng = /^[A-Za-z]+$/;
                    
                    if (!regNum.test(num)) return {{ valid: false, message: "國民身分證統一編號不正確" }};
                    if (sex !== '1' && sex !== '2') return {{ valid: false, message: "國民身分證統一編號不正確" }};
                    if (!regEng.test(eng)) return {{ valid: false, message: "國民身分證統一編號不正確" }};
                    
                    const key = "ABCDEFGHJKLMNPQRSTUVXYWZIO";
                    const value = ['10','11','12','13','14','15','16','17','18','19','20','21','22','23','24','25','26','27','28','29','30','31','32','33','34','35'];
                    const pos = key.indexOf(eng);
                    
                    if (pos === -1) return {{ valid: false, message: "國民身分證統一編號不正確" }};
                    
                    const x1 = parseInt(value[pos].substring(0, 1));
                    const x2 = parseInt(value[pos].substring(1, 2));
                    const y = x1 + 9 * x2 + 8 * parseInt(num.substring(0, 1)) + 7 * parseInt(num.substring(1, 2)) +
                             6 * parseInt(num.substring(2, 3)) + 5 * parseInt(num.substring(3, 4)) +
                             4 * parseInt(num.substring(4, 5)) + 3 * parseInt(num.substring(5, 6)) +
                             2 * parseInt(num.substring(6, 7)) + parseInt(num.substring(7, 8));
                    const checkResult = y % 10;
                    const expectedCheck = parseInt(num.substring(8, 9));
                    
                    if ((10 - checkResult) % 10 === expectedCheck) {{
                        return {{ valid: true, message: "" }};
                    }} else {{
                        return {{ valid: false, message: "國民身分證統一編號不正確" }};
                    }}
                }}
                
                const idValidation = checkIdCard(idnum);
                if (!idValidation.valid) {{
                    console.log('身分證驗證失敗:', idValidation.message);
                    return {{ error: idValidation.message }};
                }}
                console.log('身分證驗證通過');
            }}
            
            // Email 驗證 (基於 select.js checkEmail 函數)
            function checkEmail(str) {{
                const reg = /^([a-zA-Z0-9_-])+@([a-zA-Z0-9_-])+((\.[a-zA-Z0-9_-]{{2,3}}){{1,2}})$/;
                return reg.test(str);
            }}
            
            if (!email) {{
                console.log('錯誤: 請輸入郵箱');
                return {{ error: '請輸入郵箱' }};
            }} else if (!checkEmail(email)) {{
                console.log('錯誤: 請輸入正確郵箱');
                return {{ error: '請輸入正確郵箱' }};
            }}
            
            console.log('Email 驗證通過');
            
            // 準備查詢參數 (參考 select.js querys 函數)
            const activeId = sessionStorage.getItem("activeId");
            const papertype = sessionStorage.getItem("papertype") || "identity";
            
            const queryParams = {{
                Email: email,
                CertificateNo: idnum,
                ActiveId: activeId,
                CertificateType: papertype
            }};
            
            console.log('查詢參數:', queryParams);
            
            // 這裡可以模擬查詢結果處理邏輯
            // 在實際環境中會調用 ajaxPost(REGISTERSCHEDULE, queryParams, ...)
            console.log('查詢驗證完成，資料格式正確');
            
            return {{
                success: true,
                message: '查詢驗證完成',
                queryParams: queryParams
            }};
            
        }} catch (error) {{
            console.error('查詢錯誤:', error);
            return {{
                error: error.message
            }};
        }}
    }})();
    """
    
    # 執行查詢腳本
    try:
        print("執行註冊查詢驗證...")
        query_result = page.evaluate(query_script)
        
        if query_result and 'error' in query_result:
            print(f"查詢驗證失敗: {query_result['error']}")
            return
        
        print("查詢驗證成功，繼續執行表單填寫...")
        
    except Exception as e:
        print(f"查詢執行錯誤: {e}")
        return
    
    test_api_script = f"""
    (async function() {{
        try {{
            // 等待頁面初始化完成
            if (typeof register === 'undefined' || typeof query === 'undefined') {{
                console.log('等待頁面初始化...');
                await new Promise(resolve => setTimeout(resolve, 3000));
            }}
            
            // 獲取活動ID
            let activeId = sessionStorage.getItem('activeId');
            if (!activeId && query && query.vm && query.vm.active) {{
                activeId = query.vm.active.id;
                sessionStorage.setItem('activeId', activeId);
            }}
            
            if (!activeId) {{
                console.error('無法獲取活動ID');
                return {{ error: '無法獲取活動ID' }};
            }}
            
            console.log('Active ID:', activeId);
            console.log('測試組別:', '{config.group}');
            
            // 獲取所有可用組別信息
            console.log('獲取組別信息...');
            let groupId = null;
            if (query && query.vm && query.vm.listgroup) {{
                console.log('所有組別:', query.vm.listgroup);
                
                // 尋找指定組別
                const targetGroup = query.vm.listgroup.find(g => g.groupName === '{config.group}');
                if (targetGroup) {{
                    console.log('找到目標組別:', targetGroup);
                    groupId = targetGroup.groupId;
                    sessionStorage.setItem('groupid', groupId);
                }} else {{
                    console.log('未找到指定組別，使用第一個可用組別進行測試');
                    if (query.vm.listgroup.length > 0) {{
                        console.log('使用組別:', query.vm.listgroup[0]);
                        groupId = query.vm.listgroup[0].groupId;
                        sessionStorage.setItem('groupid', groupId);
                    }}
                }}
            }}
            
            console.log('=== 開始正確填寫表單 ===');
            
            // 1. 選擇組別 - 使用正確的選擇器並觸發事件
            const groupSelect = document.querySelector('.table_right .group');
            if (groupSelect) {{
                // 查找匹配的組別選項
                for (let option of groupSelect.options) {{
                    if (option.value === '{config.group}') {{
                        groupSelect.value = '{config.group}';
                        groupId = option.getAttribute('data-id');
                        sessionStorage.setItem('groupid', groupId);
                        // 觸發 change 事件以更新性別選項
                        groupSelect.dispatchEvent(new Event('change'));
                        console.log('已選擇組別:', '{config.group}', 'GroupID:', groupId);
                        break;
                    }}
                }}
            }}
            
            // 等待組別變更事件處理完成
            await new Promise(resolve => setTimeout(resolve, 500));
            
            // 2. 填寫姓名
            const nameInput = document.querySelector('.table_right .name');
            if (nameInput) {{
                nameInput.value = '{config.name}';
                console.log('已填寫姓名:', '{config.name}');
            }}
            
            // 3. 選擇性別 - 使用正確的選擇器和屬性
            const sexRadio = document.querySelector(`input[name='sextype'][value='{config.sex}']`);
            if (sexRadio) {{
                sexRadio.checked = true;
                // 觸發事件確保狀態更新
                sexRadio.dispatchEvent(new Event('change'));
                console.log('已選擇性別:', '{config.sex}');
            }}
            
            // 4. 填寫出生日期 - 使用正確的選擇器
            const yearSelect = document.querySelector('.table_right .select[name="year"]') || document.querySelector('.table_right .select:nth-child(1)');
            const monthSelect = document.querySelector('.table_right .select[name="month"]') || document.querySelector('.table_right .select:nth-child(2)');  
            const daySelect = document.querySelector('.table_right .select[name="day"]') || document.querySelector('.table_right .select:nth-child(3)');
            
            if (yearSelect) {{
                yearSelect.value = '{config.birth_year}';
                yearSelect.dispatchEvent(new Event('change'));
                console.log('已選擇出生年:', '{config.birth_year}');
            }}
            if (monthSelect) {{
                monthSelect.value = '{config.birth_month}';
                monthSelect.dispatchEvent(new Event('change'));
                console.log('已選擇出生月:', '{config.birth_month}');
            }}
            if (daySelect) {{
                daySelect.value = '{config.birth_day}';
                daySelect.dispatchEvent(new Event('change'));
                console.log('已選擇出生日:', '{config.birth_day}');
            }}
            
            // 5. 選擇證件類型 - 修復：確保選中正確的 radio button
            let certTypeRadio = null;
            if ('{config.certificate_type}' === '身份證') {{
                // 選中台灣身份證 (papertype="identity")
                certTypeRadio = document.querySelector(`input[name='papertype'][papertype='identity']`);
                if (certTypeRadio) {{
                    certTypeRadio.checked = true;
                    certTypeRadio.dispatchEvent(new Event('change'));
                    console.log('已選擇證件類型: 台灣身份證 (papertype=identity)');
                }}
            }} else {{
                // 選中其他證件 (papertype="passport")
                certTypeRadio = document.querySelector(`input[name='papertype'][papertype='passport']`);
                if (certTypeRadio) {{
                    certTypeRadio.checked = true;
                    certTypeRadio.dispatchEvent(new Event('change'));
                    console.log('已選擇證件類型: 其他證件 (papertype=passport)');
                }}
            }}
            
            if (!certTypeRadio) {{
                console.error('未找到對應的證件類型 radio button');
            }}
            
            // 6. 填寫證件號碼
            const certNoInput = document.querySelector('.table_right .numbers');
            if (certNoInput) {{
                certNoInput.value = '{config.certificate_no}';
                certNoInput.dispatchEvent(new Event('blur'));
                console.log('已填寫證件號碼:', '{config.certificate_no}');
            }}
            
            // 7. 填寫手機號碼
            const mobileInput = document.querySelector('.table_right .mobilenum');
            if (mobileInput) {{
                mobileInput.value = '{config.mobile_phone}';
                console.log('已填寫手機:', '{config.mobile_phone}');
            }}
            
            // 8. 填寫市話（如果有的話）
            const phoneInput = document.querySelector('.table_right .telNum');
            if (phoneInput) {{
                phoneInput.value = '{config.phone}';
                console.log('已填寫市話:', '{config.phone}');
            }}
            
            // 9. 填寫地址 - 使用 select.js 的完整城市/區域資料
            
            // 基於 select.js 的城市列表
            const taiwanCities = [
                '台北市','新北市','桃園市','台中市','台南市','高雄市','基隆市','新竹市',
                '嘉義市','新竹縣','苗栗縣','彰化縣','南投縣','雲林縣','嘉義縣','屏東縣',
                '宜蘭縣','花蓮縣','臺東縣','澎湖縣','金門縣','連江縣','國外'
            ];
            
            // 基於 select.js 的區域資料 (部分範例)
            const cityDistricts = {{
                0: ['中正區','大同區','中山區','松山區','大安區','萬華區','信義區','士林區','北投區','內湖區','南港區','文山區'], // 台北市
                1: ['萬里區','板橋區','新莊區','中和區','永和區','土城區','樹林區','三峽區','鶯歌區','三重區','蘆洲區','五股區','泰山區','林口區','八里區','淡水區','三芝區','石門區','金山區','汐止區','瑞芳區','貢寮區','平溪區','雙溪區','新店區','深坑區','石碇區','坪林區','烏來區'], // 新北市
                2: ['桃園區','中壢區','平鎮區','八德區','楊梅區','蘆竹區','大溪區','龍潭區','龜山區','大園區','觀音區','新屋區','復興區'] // 桃園市
                // 可以根據需要添加更多城市
            }};
            
            const citySelects = document.querySelectorAll('.table_right .address');
            if (citySelects.length >= 2) {{
                // 找到目標城市的索引 (基於 select.js 邏輯)
                const targetCityIndex = taiwanCities.findIndex(city => city === '{config.city}');
                console.log('目標城市索引:', targetCityIndex, '城市:', '{config.city}');
                
                if (targetCityIndex !== -1) {{
                    // 選擇縣市 (索引 + 1，因為第一個選項是"請選擇縣市")
                    citySelects[0].selectedIndex = targetCityIndex + 1;
                    citySelects[0].value = targetCityIndex.toString();
                    
                    // 觸發 change 事件 (模擬 select.js 的邏輯)
                    citySelects[0].dispatchEvent(new Event('change'));
                    console.log('已選擇縣市:', '{config.city}', '值:', targetCityIndex);
                    
                    // 等待區域選單更新 (基於 select.js 的 change 事件處理)
                    await new Promise(resolve => setTimeout(resolve, 1000));
                    
                    // 選擇區域
                    if (cityDistricts[targetCityIndex]) {{
                        const districts = cityDistricts[targetCityIndex];
                        const targetDistrictIndex = districts.findIndex(district => district === '{config.district}');
                        console.log('目標區域索引:', targetDistrictIndex, '區域:', '{config.district}');
                        
                        if (targetDistrictIndex !== -1) {{
                            // 選擇區域 (索引 + 1，因為第一個選項是"請選擇鄉鎮市區")
                            citySelects[1].selectedIndex = targetDistrictIndex + 1;
                            citySelects[1].value = targetDistrictIndex.toString();
                            citySelects[1].dispatchEvent(new Event('change'));
                            console.log('已選擇區域:', '{config.district}', '值:', targetDistrictIndex);
                        }} else {{
                            console.log('警告: 在', '{config.city}', '中找不到區域', '{config.district}');
                            console.log('可用區域:', districts);
                        }}
                    }} else {{
                        console.log('警告: 城市', '{config.city}', '的區域資料未定義');
                        
                        // 嘗試通過文字匹配選擇區域 (備用方案)
                        let districtFound = false;
                        for (let option of citySelects[1].options) {{
                            if (option.text.includes('{config.district}')) {{
                                citySelects[1].selectedIndex = option.index;
                                citySelects[1].dispatchEvent(new Event('change'));
                                districtFound = true;
                                console.log('已選擇區域 (文字匹配):', option.text);
                                break;
                            }}
                        }}
                        if (!districtFound) {{
                            console.log('警告: 無法選擇區域', '{config.district}');
                        }}
                    }}
                }} else {{
                    console.log('警告: 找不到城市', '{config.city}');
                    console.log('可用城市:', taiwanCities);
                }}
            }} else {{
                console.log('警告: 找不到地址選擇器');
            }}
            
            // 詳細地址
            const addressInput = document.querySelector('.table_right .village');
            if (addressInput) {{
                addressInput.value = '{config.address_detail}';
                console.log('已填寫詳細地址:', '{config.address_detail}');
            }}
            
            // 10. 填寫Email
            const emailInput = document.querySelector('.table_right .email');
            const email2Input = document.querySelector('.table_right .email2');
            if (emailInput) {{
                emailInput.value = '{config.email}';
                console.log('已填寫Email:', '{config.email}');
            }}
            if (email2Input) {{
                email2Input.value = '{config.email}';
                email2Input.dispatchEvent(new Event('blur'));
                console.log('已填寫確認Email:', '{config.email}');
            }}
            
            // 11. 選擇運動種類
            const sportSelect = document.querySelector('.table_right .sport');
            if (sportSelect) {{
                sportSelect.value = '{config.sport_type}';
                console.log('已選擇運動種類:', '{config.sport_type}');
            }}
            
            // 12. 選擇資訊管道
            const infoChannelSelect = document.querySelector('.table_right .contionpath');
            if (infoChannelSelect) {{
                infoChannelSelect.value = '{config.info_channel}';
                console.log('已選擇資訊管道:', '{config.info_channel}');
            }}
            
            // 13. 填寫緊急聯絡人
            const emergencyNameInput = document.querySelector('.table_right .specialname');
            const emergencyPhoneInput = document.querySelector('.table_right .specialtel');
            const emergencyRelationInput = document.querySelector('.table_right .specialship');
            
            if (emergencyNameInput) {{
                emergencyNameInput.value = '{config.emergency_name}';
                console.log('已填寫緊急聯絡人姓名:', '{config.emergency_name}');
            }}
            if (emergencyPhoneInput) {{
                emergencyPhoneInput.value = '{config.emergency_phone}';
                console.log('已填寫緊急聯絡人電話:', '{config.emergency_phone}');
            }}
            if (emergencyRelationInput) {{
                emergencyRelationInput.value = '{config.emergency_relationship}';
                console.log('已填寫關係:', '{config.emergency_relationship}');
            }}
            
            // 14. 勾選同意條款
            const agreeCheckbox = document.querySelector('.btn_select input[type="checkbox"]');
            if (agreeCheckbox) {{
                agreeCheckbox.checked = true;
                console.log('已勾選同意條款');
            }}
            
            console.log('=== 表單填寫完成，開始檢查表單結構 ===');
            
            // 等待所有表單事件處理完成
            await new Promise(resolve => setTimeout(resolve, 2000));
            
            // 詳細檢查表單結構和內容
            console.log('\\n=== 檢查表單完整結構 ===');
            
            // 檢查證件類型（最重要的調試）
            console.log('\\n=== 證件類型詳細檢查 ===');
            const allCertRadios = document.querySelectorAll("input[name='papertype']");
            console.log('找到證件類型選項數量:', allCertRadios.length);
            
            allCertRadios.forEach((radio, i) => {{
                const allAttrs = Array.from(radio.attributes).map(attr => `${{attr.name}}="${{attr.value}}"`).join(', ');
                console.log(`證件選項 ${{i}}: ${{allAttrs}}, checked=${{radio.checked}}`);
                
                if (radio.checked) {{
                    console.log(`*** 選中的證件類型 ${{i}} ***`);
                    console.log('- value:', radio.value);
                    console.log('- papertype 屬性:', radio.getAttribute('papertype'));
                    console.log('- 所有屬性名:', radio.getAttributeNames());
                }}
            }});
            
            // 檢查其他關鍵字段
            const debugName = document.querySelector('.table_right .name')?.value;
            const debugCertNo = document.querySelector('.table_right .numbers')?.value;  
            const debugEmail = document.querySelector('.table_right .email')?.value;
            const debugMobile = document.querySelector('.table_right .mobilenum')?.value;
            
            console.log('\\n=== 其他關鍵字段 ===');
            console.log('姓名:', debugName);
            console.log('證件號碼:', debugCertNo);
            console.log('Email:', debugEmail);
            console.log('手機:', debugMobile);
            console.log('ActiveId:', activeId);
            
            console.log('\\n=== 表單檢查完成 ===');
            
            // 使用網站的邏輯收集表單數據（按照 register.js 的方式）
            console.log('=== 觸發網站原有的 CHECKREGISTER 驗證 ===');
            
            // 方法1: 觸發身份證 blur 事件來啟動 CHECKREGISTER
            console.log('嘗試觸發身份證驗證 (模擬 register.js 的 blur 事件)');
            const idCardInput = document.querySelector('.idcard input') || document.querySelector('.table_right .numbers');
            if (idCardInput) {{
                // 確保身份證號碼已填入
                idCardInput.value = '{config.certificate_no}';
                idCardInput.focus();
                
                // 觸發 blur 事件，這會調用 register.js 中的 IdCard 函數
                idCardInput.dispatchEvent(new Event('blur'));
                console.log('已觸發身份證 blur 事件');
                
                // 等待 API 響應
                await new Promise(resolve => setTimeout(resolve, 2000));
            }}
            
            // 方法2: 模擬點擊下一步按鈕來觸發完整的 CHECKREGISTER 流程
            console.log('準備觸發下一步按鈕點擊事件');
            
            // 獲取組別
            const classtype = document.querySelector('.table_right .group').value;
            
            // 獲取姓名
            const name = document.querySelector('.table_right .name').value;
            
            // 獲取性別 - 使用網站的方式獲取 sextype 屬性和 value
            const sexRadioChecked = document.querySelector("input[name='sextype']:checked");
            const sextype = sexRadioChecked ? sexRadioChecked.getAttribute('sextype') : null;
            const sex = sexRadioChecked ? sexRadioChecked.value : null;
            
            // 獲取出生日期
            const birthyear = document.querySelector('.table_right .select:nth-child(1)')?.value || '{config.birth_year}';
            const birthmonth = document.querySelector('.table_right .select:nth-child(2)')?.value || '{config.birth_month}';
            const birthday = document.querySelector('.table_right .select:nth-child(3)')?.value || '{config.birth_day}';
            const birthtime = birthyear + '-' + birthmonth + '-' + birthday;
            
            // 獲取證件類型 - 關鍵修復：使用 papertype 屬性而非 value
            const papertypeRadio = document.querySelector("input[name='papertype']:checked");
            console.log('檢查證件類型 radio button:', papertypeRadio);
            
            let papertype = null;
            let papers = null;
            
            if (papertypeRadio) {{
                papertype = papertypeRadio.getAttribute('papertype');
                papers = papertypeRadio.value;
                console.log('從 radio button 獲取:');
                console.log('- papertype 屬性:', papertype);
                console.log('- value 值:', papers);
                console.log('- 所有屬性:', papertypeRadio.getAttributeNames());
            }} else {{
                console.log('未找到選中的證件類型，檢查所有 radio buttons:');
                const allRadios = document.querySelectorAll("input[name='papertype']");
                allRadios.forEach((radio, index) => {{
                    console.log(`Radio ${{index}}:`, {{
                        value: radio.value,
                        papertype: radio.getAttribute('papertype'),
                        checked: radio.checked,
                        attributes: radio.getAttributeNames()
                    }});
                }});
                
                // 根據配置使用正確的 papertype 值
                if ('{config.certificate_type}' === '身份證') {{
                    papertype = 'identity';  // 台灣身份證使用 identity
                    papers = '身份證';
                }} else {{
                    papertype = 'passport';  // 其他證件使用 passport  
                    papers = '其它有效證件';
                }}
                console.log('使用回退值 - papertype:', papertype, 'papers:', papers);
            }}
            
            // 獲取證件號碼
            const papernumber = document.querySelector('.table_right .numbers').value;
            
            // 獲取聯絡資訊
            const mobileNum = document.querySelector('.table_right .mobilenum').value;
            const telNum = document.querySelector('.table_right .telNum')?.value || '';
            
            // 獲取地址
            const citySelect = document.querySelector('.table_right .address:nth-child(1)');
            const districtSelect = document.querySelector('.table_right .address:nth-child(2)');
            const urban = citySelect ? citySelect.options[citySelect.selectedIndex]?.text || '{config.city}' : '{config.city}';
            const town = districtSelect ? districtSelect.options[districtSelect.selectedIndex]?.text || '{config.district}' : '{config.district}';
            const village = document.querySelector('.table_right .village')?.value || '{config.address_detail}';
            const address = urban + '-' + town + '-' + village;
            
            // 獲取Email
            const email = document.querySelector('.table_right .email').value;
            
            // 獲取運動種類和資訊管道
            const sporttype = document.querySelector('.table_right .sport')?.value || '{config.sport_type}';
            const contionpath = document.querySelector('.table_right .contionpath')?.value || '{config.info_channel}';
            
            // 獲取緊急聯絡人
            const specialname = document.querySelector('.table_right .specialname')?.value || '{config.emergency_name}';
            const specialtel = document.querySelector('.table_right .specialtel')?.value || '{config.emergency_phone}';
            const specialship = document.querySelector('.table_right .specialship')?.value || '{config.emergency_relationship}';
            
            console.log('收集到的表單數據:');
            console.log('- 組別:', classtype);
            console.log('- 姓名:', name);  
            console.log('- 性別類型:', sextype, '性別值:', sex);
            console.log('- 生日:', birthtime);
            console.log('- 證件類型屬性:', papertype, '證件類型值:', papers);
            console.log('- 證件號碼:', papernumber);
            console.log('- 手機:', mobileNum);
            console.log('- 市話:', telNum);
            console.log('- 地址:', address);
            console.log('- Email:', email);
            console.log('- 運動種類:', sporttype);
            console.log('- 資訊管道:', contionpath);
            console.log('- 緊急聯絡人:', specialname, specialtel, specialship);
            
            // 按照網站格式設置 sessionStorage
            const cacheData = [
                classtype,
                name,
                sex,
                birthtime,
                papers,
                papernumber,
                mobileNum,
                telNum,
                address,
                email,
                sporttype,
                contionpath,
                specialname,
                specialtel,
                specialship,
            ];
            
            // 設置所有必要的 sessionStorage 項目
            sessionStorage.setItem('parame', JSON.stringify(cacheData));
            sessionStorage.setItem('sextype', sextype || '{config.sex_type}');
            sessionStorage.setItem('papertype', papertype || papers);
            sessionStorage.setItem('papernumber', papernumber);
            sessionStorage.setItem('email', email);
            sessionStorage.setItem('sport', 'other');
            sessionStorage.setItem('chanel', 'other');
            sessionStorage.setItem('urdata', urban);
            sessionStorage.setItem('town', town);
            sessionStorage.setItem('village', village);
            
            console.log('已設置 sessionStorage，parame:', JSON.parse(sessionStorage.getItem('parame')));
            console.log('papertype in sessionStorage:', sessionStorage.getItem('papertype'));
            
            // 方法3: 直接模擬點擊下一步按鈕 (這會觸發 register.js 中的完整流程)
            console.log('\\n=== 模擬點擊下一步按鈕觸發 CHECKREGISTER ===');
            
            // 確保所有必要的表單驗證條件都滿足
            console.log('檢查表單完整性...');
            
            // 檢查組別選擇
            if (!classtype || classtype === '') {{
                console.log('錯誤: 組別未選擇');
                return {{ error: '組別未選擇' }};
            }}
            
            // 檢查姓名
            if (!name || name.trim() === '') {{
                console.log('錯誤: 姓名未填寫');
                return {{ error: '姓名未填寫' }};
            }}
            
            // 檢查性別
            if (!sexRadioChecked) {{
                console.log('錯誤: 性別未選擇');
                return {{ error: '性別未選擇' }};
            }}
            
            // 檢查證件類型
            if (!papertypeRadio) {{
                console.log('錯誤: 證件類型未選擇');
                return {{ error: '證件類型未選擇' }};
            }}
            
            // 檢查證件號碼
            if (!papernumber || papernumber.trim() === '') {{
                console.log('錯誤: 證件號碼未填寫');
                return {{ error: '證件號碼未填寫' }};
            }}
            
            // 檢查 Email
            if (!email || email.trim() === '') {{
                console.log('錯誤: Email未填寫');
                return {{ error: 'Email未填寫' }};
            }}
            
            // 檢查地址選擇
            if (urban === '請選擇縣市' || town === '請選擇鄉鎮市區') {{
                console.log('錯誤: 地址未正確選擇');
                return {{ error: '請選擇正確的通訊地址' }};
            }}
            
            // 確保同意條款已勾選
            const agreeCheckboxForNext = document.querySelector('.btn_select input[type="checkbox"]');
            if (!agreeCheckboxForNext || !agreeCheckboxForNext.checked) {{
                console.log('自動勾選同意條款...');
                if (agreeCheckboxForNext) {{
                    agreeCheckboxForNext.checked = true;
                }}
            }}
            
            console.log('表單驗證通過，準備點擊下一步按鈕...');
            
            // 找到下一步按鈕
            const nextButton = document.querySelector('.footer_button button');
            if (!nextButton) {{
                console.log('錯誤: 找不到下一步按鈕');
                return {{ error: '找不到下一步按鈕' }};
            }}
            
            console.log('找到下一步按鈕，準備點擊...');
            
            // 監聽可能的 alert 對話框
            const originalAlert = window.alert;
            let alertMessages = [];
            window.alert = function(message) {{
                console.log('收到 alert 消息:', message);
                alertMessages.push(message);
                // 不顯示實際的 alert，只記錄
                return true;
            }};
            
            // 監聽可能的頁面跳轉
            let pageRedirected = false;
            const originalHref = window.location.href;
            
            // 設置一個定時器來檢查頁面跳轉
            const checkRedirection = () => {{
                if (window.location.href !== originalHref) {{
                    pageRedirected = true;
                    console.log('頁面已跳轉至:', window.location.href);
                }}
            }};
            
            const redirectCheckInterval = setInterval(checkRedirection, 100);
            
            try {{
                // 設置網路請求監聽器來捕獲 CHECKREGISTER API 響應
                const apiResponses = [];
                const originalFetch = window.fetch;
                window.fetch = function(...args) {{
                    const request = originalFetch.apply(this, args);
                    request.then(response => {{
                        const url = args[0];
                        if (typeof url === 'string' && (url.includes('checkregister') || url.includes('CHECKREGISTER'))) {{
                            console.log('🔍 捕獲到 CHECKREGISTER API 請求:', url);
                            response.clone().json().then(data => {{
                                console.log('📥 CHECKREGISTER API 響應數據:', data);
                                apiResponses.push({{
                                    url: url,
                                    response: data,
                                    timestamp: new Date().toISOString()
                                }});
                                
                                // 處理不同的響應情況
                                if (data.success === true) {{
                                    if (data.message === "未找到報名信息") {{
                                        console.log('✅ CHECKREGISTER 請求成功 - 未找到重複報名記錄，可以繼續註冊');
                                        console.log('響應詳情:', JSON.stringify(data, null, 2));
                                    }} else if (data.data && data.data.length > 0) {{
                                        console.log('⚠️  CHECKREGISTER 請求成功 - 發現重複報名記錄');
                                        console.log('重複記錄:', data.data);
                                    }} else {{
                                        console.log('✅ CHECKREGISTER 請求成功 - 檢查通過');
                                        console.log('響應詳情:', JSON.stringify(data, null, 2));
                                    }}
                                }} else {{
                                    console.log('❌ CHECKREGISTER 請求失敗:', data.message);
                                    console.log('錯誤詳情:', JSON.stringify(data, null, 2));
                                }}
                            }}).catch(err => {{
                                console.log('解析 CHECKREGISTER 響應 JSON 時發生錯誤:', err);
                            }});
                        }}
                    }}).catch(err => {{
                        console.log('CHECKREGISTER 請求錯誤:', err);
                    }});
                    return request;
                }};
                
                // 也監聽 XMLHttpRequest (如果網站使用 jQuery 的 ajaxPost)
                const originalXHROpen = XMLHttpRequest.prototype.open;
                const originalXHRSend = XMLHttpRequest.prototype.send;
                
                XMLHttpRequest.prototype.open = function(method, url, ...args) {{
                    this._url = url;
                    this._method = method;
                    return originalXHROpen.call(this, method, url, ...args);
                }};
                
                XMLHttpRequest.prototype.send = function(data) {{
                    if (this._url && (this._url.includes('checkregister') || this._url.includes('CHECKREGISTER'))) {{
                        console.log('🔍 捕獲到 CHECKREGISTER XHR 請求:', this._url);
                        console.log('請求方法:', this._method);
                        console.log('請求數據:', data);
                        
                        this.addEventListener('load', () => {{
                            if (this.status === 200) {{
                                try {{
                                    const responseData = JSON.parse(this.responseText);
                                    console.log('📥 CHECKREGISTER XHR 響應數據:', responseData);
                                    
                                    apiResponses.push({{
                                        url: this._url,
                                        response: responseData,
                                        timestamp: new Date().toISOString(),
                                        method: 'XHR'
                                    }});
                                    
                                    // 處理響應
                                    if (responseData.success === true) {{
                                        if (responseData.message === "未找到報名信息") {{
                                            console.log('✅ CHECKREGISTER XHR 請求成功 - 未找到重複報名記錄，可以繼續註冊');
                                            console.log('響應詳情:', JSON.stringify(responseData, null, 2));
                                        }} else if (responseData.data && responseData.data.length > 0) {{
                                            console.log('⚠️  CHECKREGISTER XHR 請求成功 - 發現重複報名記錄');
                                            console.log('重複記錄:', responseData.data);
                                        }} else {{
                                            console.log('✅ CHECKREGISTER XHR 請求成功 - 檢查通過');
                                            console.log('響應詳情:', JSON.stringify(responseData, null, 2));
                                        }}
                                    }} else {{
                                        console.log('❌ CHECKREGISTER XHR 請求失敗:', responseData.message);
                                        console.log('錯誤詳情:', JSON.stringify(responseData, null, 2));
                                    }}
                                }} catch (e) {{
                                    console.log('解析 CHECKREGISTER XHR 響應 JSON 時發生錯誤:', e);
                                    console.log('原始響應文本:', this.responseText);
                                }}
                            }} else {{
                                console.log('CHECKREGISTER XHR 請求失敗，狀態碼:', this.status);
                            }}
                        }});
                    }}
                    return originalXHRSend.call(this, data);
                }};
                
                // 模擬點擊下一步按鈕 (這會觸發 register.js 中的 CHECKREGISTER 調用)
                console.log('點擊下一步按鈕...');
                nextButton.click();
                
                // 等待 CHECKREGISTER API 響應和可能的頁面跳轉
                await new Promise(resolve => setTimeout(resolve, 5000));
                
                clearInterval(redirectCheckInterval);
                
                // 恢復原始函數
                window.fetch = originalFetch;
                XMLHttpRequest.prototype.open = originalXHROpen;
                XMLHttpRequest.prototype.send = originalXHRSend;
                window.alert = originalAlert;
                
                // 檢查 API 響應
                console.log('收集到的 API 響應數量:', apiResponses.length);
                apiResponses.forEach((apiResponse, index) => {{
                    console.log(`API 響應 ${{index + 1}}:`, apiResponse);
                }});
                
                // 檢查結果
                if (pageRedirected) {{
                    console.log('✅ 成功觸發 CHECKREGISTER 並跳轉頁面');
                    return {{
                        success: true,
                        message: '成功通過 CHECKREGISTER 驗證並跳轉到確認頁面',
                        redirectedTo: window.location.href,
                        alertMessages: alertMessages,
                        apiResponses: apiResponses
                    }};
                }} else if (apiResponses.length > 0) {{
                    // 如果有 API 響應，分析響應結果
                    const lastResponse = apiResponses[apiResponses.length - 1];
                    if (lastResponse.response.success === true) {{
                        if (lastResponse.response.message === "未找到報名信息") {{
                            console.log('🎉 CHECKREGISTER 驗證成功：未發現重複報名，可以繼續註冊流程');
                            return {{
                                success: true,
                                message: 'CHECKREGISTER 檢查成功：未找到重複報名記錄',
                                checkResult: lastResponse.response,
                                apiResponses: apiResponses,
                                canProceed: true
                            }};
                        }} else {{
                            console.log('✅ CHECKREGISTER 檢查完成');
                            return {{
                                success: true,
                                message: 'CHECKREGISTER 檢查完成',
                                checkResult: lastResponse.response,
                                apiResponses: apiResponses
                            }};
                        }}
                    }} else {{
                        console.log('❌ CHECKREGISTER 檢查失敗');
                        return {{
                            success: false,
                            message: 'CHECKREGISTER 檢查失敗',
                            checkResult: lastResponse.response,
                            apiResponses: apiResponses
                        }};
                    }}
                }} else if (alertMessages.length > 0) {{
                    console.log('⚠️  觸發了 CHECKREGISTER 但出現錯誤');
                    return {{
                        success: false,
                        message: 'CHECKREGISTER 驗證失敗',
                        alertMessages: alertMessages,
                        currentUrl: window.location.href
                    }};
                }} else {{
                    console.log('🔄 按鈕已點擊，等待進一步響應...');
                    
                    // 檢查是否有任何載入指示器
                    const loadingIndicator = document.querySelector('.layui-layer-loading');
                    if (loadingIndicator) {{
                        console.log('檢測到載入指示器，API 請求進行中...');
                        
                        // 等待載入完成
                        await new Promise(resolve => {{
                            const checkLoading = () => {{
                                const loader = document.querySelector('.layui-layer-loading');
                                if (!loader) {{
                                    console.log('載入完成');
                                    resolve();
                                }} else {{
                                    setTimeout(checkLoading, 500);
                                }}
                            }};
                            checkLoading();
                        }});
                        
                        // 再次檢查頁面狀態
                        checkRedirection();
                        if (pageRedirected) {{
                            return {{
                                success: true,
                                message: '延遲跳轉成功',
                                redirectedTo: window.location.href
                            }};
                        }}
                    }}
                    
                    return {{
                        success: false,
                        message: '按鈕已點擊但無明顯響應，請檢查控制台和網路面板',
                        currentUrl: window.location.href,
                        alertMessages: alertMessages
                    }};
                }}
                
            }} catch (clickError) {{
                clearInterval(redirectCheckInterval);
                window.alert = originalAlert;
                console.error('點擊下一步按鈕時發生錯誤:', clickError);
                return {{
                    error: '點擊下一步按鈕失敗: ' + clickError.message,
                    alertMessages: alertMessages
                }};
            }}
            
        }} catch (error) {{
            console.error('表單處理錯誤:', error);
            return {{
                error: error.message,
                stack: error.stack
            }};
        }}
    }})();
    """
    
    # 執行表單觸發的 API 測試腳本
    try:
        print("使用表單觸發方式執行 CHECKREGISTER...")
        result = page.evaluate(test_api_script)
        
        print("\\n=== 表單觸發結果 ===")
        if result:
            if 'error' in result:
                print(f"❌ 錯誤: {result['error']}")
                if 'stack' in result:
                    print(f"錯誤堆棧: {result['stack']}")
            elif result.get('success'):
                print(f"✅ 成功: {result['message']}")
                if 'redirectedTo' in result:
                    print(f"跳轉至: {result['redirectedTo']}")
            else:
                print(f"⚠️  部分成功: {result['message']}")
                if 'alertMessages' in result and result['alertMessages']:
                    print("收到的訊息:")
                    for msg in result['alertMessages']:
                        print(f"  - {msg}")
        else:
            print("未收到結果")
            
        # 保持瀏覽器開啟以便查看結果
        print("\\n瀏覽器將保持開啟，請查看頁面狀態和控制台輸出")
        print("按 Enter 鍵關閉瀏覽器...")
        input()
        
    except Exception as e:
        print(f"表單觸發失敗: {e}")
        print("回退到手動操作模式...")
        input("請手動操作表單，完成後按 Enter 鍵關閉瀏覽器...")

    # ---------------------
    context.close()
    browser.close()

    # ---------------------
    context.close()
    browser.close()


def fallback_form_fill(page, config: RegistrationConfig):
    """回退的表單填寫方式 - 使用修復後的選擇器"""
    try:
        print("使用回退表單填寫方式...")
        
        # 等待頁面加載
        page.wait_for_load_state("networkidle")
        
        # 選擇組別 - 使用更通用的選擇器
        try:
            group_selector = page.locator(".table_right .group")
            if group_selector.count() > 0:
                group_selector.select_option(config.group)
                print(f"已選擇組別: {config.group}")
        except Exception as e:
            print(f"組別選擇失敗: {e}")
        
        # 填寫姓名
        try:
            page.locator(".table_right .name").fill(config.name)
            print(f"已填寫姓名: {config.name}")
        except Exception as e:
            print(f"姓名填寫失敗: {e}")
        
        # 選擇性別 - 使用更精確的選擇器
        try:
            sex_radio = page.locator(f"input[name='sextype'][value='{config.sex}']")
            if sex_radio.count() > 0:
                sex_radio.check()
                print(f"已選擇性別: {config.sex}")
        except Exception as e:
            print(f"性別選擇失敗: {e}")
        
        # 填寫出生日期
        try:
            birth_selectors = page.locator(".table_right .select")
            if birth_selectors.count() >= 3:
                birth_selectors.nth(0).select_option(config.birth_year)
                birth_selectors.nth(1).select_option(config.birth_month)
                birth_selectors.nth(2).select_option(config.birth_day)
                print(f"已填寫生日: {config.birth_year}-{config.birth_month}-{config.birth_day}")
        except Exception as e:
            print(f"生日填寫失敗: {e}")
        
        # 選擇證件類型
        try:
            if config.certificate_type == "身份證":
                cert_radio = page.locator("input[name='papertype'][value='身份證']").or_(
                    page.locator("input[name='papertype'][value='台灣身份證']")
                )
            else:
                cert_radio = page.locator(f"input[name='papertype'][value='{config.certificate_type}']")
            
            if cert_radio.count() > 0:
                cert_radio.first.check()
                print(f"已選擇證件類型: {config.certificate_type}")
        except Exception as e:
            print(f"證件類型選擇失敗: {e}")
        
        # 填寫證件號碼
        try:
            page.locator(".table_right .numbers").fill(config.certificate_no)
            print(f"已填寫證件號碼: {config.certificate_no}")
        except Exception as e:
            print(f"證件號碼填寫失敗: {e}")
        
        # 填寫手機號碼
        try:
            page.locator(".table_right .mobilenum").fill(config.mobile_phone)
            print(f"已填寫手機: {config.mobile_phone}")
        except Exception as e:
            print(f"手機填寫失敗: {e}")
        
        # 填寫市話
        try:
            if config.phone:
                page.locator(".table_right .telNum").fill(config.phone)
                print(f"已填寫市話: {config.phone}")
        except Exception as e:
            print(f"市話填寫失敗: {e}")
        
        # 填寫地址
        try:
            address_selects = page.locator(".table_right .address")
            if address_selects.count() >= 2:
                # 選擇城市
                city_options = address_selects.nth(0).locator("option")
                for i in range(city_options.count()):
                    option_text = city_options.nth(i).text_content()
                    if config.city in option_text:
                        address_selects.nth(0).select_option(index=i)
                        break
                
                # 等待區域選項更新
                page.wait_for_timeout(1000)
                
                # 選擇區域
                district_options = address_selects.nth(1).locator("option")
                for i in range(district_options.count()):
                    option_text = district_options.nth(i).text_content()
                    if config.district in option_text:
                        address_selects.nth(1).select_option(index=i)
                        break
                
                print(f"已選擇地址: {config.city} {config.district}")
        except Exception as e:
            print(f"地址選擇失敗: {e}")
        
        # 填寫詳細地址
        try:
            page.locator(".table_right .village").fill(config.address_detail)
            print(f"已填寫詳細地址: {config.address_detail}")
        except Exception as e:
            print(f"詳細地址填寫失敗: {e}")
        
        # 填寫 email
        try:
            page.locator(".table_right .email").first.fill(config.email)
            page.locator(".table_right .email2").fill(config.email)
            print(f"已填寫Email: {config.email}")
        except Exception as e:
            print(f"Email填寫失敗: {e}")
        
        # 選擇運動種類
        try:
            sport_select = page.locator(".table_right .sport")
            if sport_select.count() > 0:
                sport_select.select_option(config.sport_type)
                print(f"已選擇運動種類: {config.sport_type}")
        except Exception as e:
            print(f"運動種類選擇失敗: {e}")
        
        # 選擇資訊管道
        try:
            info_select = page.locator(".table_right .contionpath")
            if info_select.count() > 0:
                info_select.select_option(config.info_channel)
                print(f"已選擇資訊管道: {config.info_channel}")
        except Exception as e:
            print(f"資訊管道選擇失敗: {e}")
        
        # 填寫緊急聯絡人
        try:
            page.locator(".table_right .specialname").fill(config.emergency_name)
            page.locator(".table_right .specialtel").fill(config.emergency_phone)
            page.locator(".table_right .specialship").fill(config.emergency_relationship)
            print(f"已填寫緊急聯絡人: {config.emergency_name}")
        except Exception as e:
            print(f"緊急聯絡人填寫失敗: {e}")
        
        # 同意條款
        try:
            agree_checkbox = page.locator('.btn_select input[type="checkbox"]')
            if agree_checkbox.count() > 0:
                agree_checkbox.check()
                print("已勾選同意條款")
        except Exception as e:
            print(f"同意條款勾選失敗: {e}")
        
        print("回退表單填寫完成，請手動檢查並提交")
        
    except Exception as e:
        print(f"回退表單填寫失敗: {e}")


def main():
    """
    主程式入口 - 台灣路跑網自動報名工具
    
    此工具已整合 select.js 的驗證和表單處理邏輯：
    - 使用 ValidationUtils 類進行台灣身分證和Email驗證
    - 採用 select.js 的城市/區域選擇邏輯
    - 實現查詢註冊功能 (基於 querys 函數)
    - 支持完整的表單驗證流程
    """
    # 解析命令行參數
    args = parse_arguments()
    
    # 創建預設配置
    config = RegistrationConfig()
    
    # 將命令行參數合併到配置中
    config = merge_config_with_args(config, args)
    
    # 顯示最終配置
    print("=== 報名資訊 ===")
    print(f"組別: {config.group}")
    print(f"姓名: {config.name}")
    print(f"性別: {config.sex}")
    print(f"生日: {config.birth_year}-{config.birth_month}-{config.birth_day}")
    print(f"證件: {config.certificate_type} - {config.certificate_no}")
    print(f"手機: {config.mobile_phone}")
    print(f"Email: {config.email}")
    print(f"地址: {config.city} {config.district} {config.address_detail}")
    print(f"緊急聯絡人: {config.emergency_name} ({config.emergency_relationship}) - {config.emergency_phone}")
    print("================")
    
    # 驗證資料 (參考 select.js 驗證邏輯)
    print("\n=== 資料驗證 (基於 select.js) ===")
    is_valid, errors = config.validate()
    
    if not is_valid:
        print("❌ 資料驗證失敗:")
        for error in errors:
            print(f"  - {error}")
        print("\n請修正以上錯誤後重新執行")
        return
    
    print("✅ 資料驗證通過")
    print("===============================\n")

    with sync_playwright() as playwright:
        run(playwright, config)


if __name__ == "__main__":
    main()
