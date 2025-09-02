#!/usr/bin/env python3
"""
台灣路跑網表單驗證調試工具
使用 Playwright 來調試 register.js 中的 Verification 函數
"""

import re
import json
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from playwright.sync_api import Playwright, sync_playwright, expect


@dataclass
class FormData:
    """表單數據結構"""
    # 基本資訊
    group: str = "C組"
    name: str = "王志明"
    sex: str = "男/Male"
    
    # 出生日期
    birth_year: str = "1994"
    birth_month: str = "5"
    birth_day: str = "15"
    
    # 證件資訊
    certificate_type: str = "身份證"
    certificate_no: str = "A109728019"  # 符合台灣身分證格式的測試號碼
    
    # 聯絡資訊
    mobile_phone: str = "0912345678"
    phone: str = ""
    email: str = "test@example.com"
    email2: str = "test@example.com"
    
    # 地址
    city: str = "新北市"
    district: str = "板橋區"
    address_detail: str = "中山路一段88號"
    
    # 緊急聯絡人
    emergency_name: str = "緊急聯絡人"
    emergency_phone: str = "0987654321"
    emergency_relationship: str = "配偶"
    
    # 其他
    sport_type: str = "其他"
    info_channel: str = "其他"
    agree_terms: bool = True


class FormValidationDebugger:
    """表單驗證調試器"""
    
    def __init__(self, form_data: FormData):
        self.form_data = form_data
        self.validation_errors = []
        
    def run_debug(self, playwright: Playwright) -> Dict[str, Any]:
        """執行調試"""
        browser = playwright.chromium.launch(headless=False, slow_mo=1000)
        context = browser.new_context()
        page = context.new_page()
        
        try:
            # 1. 導航到報名頁面
            print("📍 正在導航到台灣路跑網...")
            page.goto("https://twrunner.soonnet.org/road_run/index.html")
            page.wait_for_load_state("networkidle")
            
            # 2. 點擊報名按鈕
            print("🖱️  點擊報名按鈕...")
            page.get_by_role("link", name="我要報名").click()
            page.wait_for_load_state("networkidle")
            
            # 3. 填寫表單
            print("📝 開始填寫表單...")
            self._fill_form(page)
            
            # 4. 在點擊提交前先調試驗證邏輯
            print("🔍 開始調試驗證邏輯...")
            debug_result = self._debug_verification_logic(page)
            
            # 5. 嘗試提交表單並捕獲結果
            print("📤 嘗試提交表單...")
            submit_result = self._attempt_submit(page)
            
            # 保持浏览器打开，等待用户操作
            print("\n🔍 调试完成！浏览器将保持打开状态，您可以进行后续操作...")
            print("💡 当您完成后续操作后，请按 Enter 键关闭浏览器...")
            input("按 Enter 键继续...")
            
            return {
                "form_data": self.form_data.__dict__,
                "debug_result": debug_result,
                "submit_result": submit_result,
                "validation_errors": self.validation_errors
            }
            
        except Exception as e:
            print(f"❌ 調試過程中發生錯誤: {e}")
            # 即使出错也等待用户确认
            print("\n💡 浏览器将保持打开状态以便检查错误，按 Enter 键关闭...")
            input("按 Enter 键继续...")
            return {
                "error": str(e),
                "form_data": self.form_data.__dict__,
                "validation_errors": self.validation_errors
            }
        finally:
            print("🔒 正在关闭浏览器...")
            browser.close()
    
    def _fill_form(self, page):
        """填寫表單 - 基於 play.py 的正確實現"""
        try:
            # 等待表單加載
            page.wait_for_selector('.table_right .group', timeout=10000)
            print("📝 開始填寫表單（基於 play.py 的正確邏輯）...")
            
            # 等待頁面初始化
            page.wait_for_timeout(2000)
            
            # 使用 JavaScript 來填寫表單，確保與 play.py 一致
            fill_form_script = f"""
            (async function() {{
                console.log('=== 開始正確填寫表單 ===');
                
                // 1. 選擇組別 - 處理已滿的組別情況
                const groupSelect = document.querySelector('.table_right .group');
                if (groupSelect) {{
                    console.log('檢查可用組別選項...');
                    let selectedGroup = false;
                    
                    // 首先檢查目標組別是否可用
                    for (let option of groupSelect.options) {{
                        if (option.value === '{self.form_data.group}' && !option.disabled) {{
                            groupSelect.value = '{self.form_data.group}';
                            const groupId = option.getAttribute('data-id');
                            if (groupId) {{
                                sessionStorage.setItem('groupid', groupId);
                            }}
                            groupSelect.dispatchEvent(new Event('change'));
                            console.log('已選擇組別:', '{self.form_data.group}', 'GroupID:', groupId);
                            selectedGroup = true;
                            break;
                        }}
                    }}
                    
                    // 如果目標組別已滿，尋找第一個可用的組別
                    if (!selectedGroup) {{
                        console.log('目標組別 {self.form_data.group} 已滿，尋找可用組別...');
                        for (let option of groupSelect.options) {{
                            if (option.value && !option.disabled && option.value !== '') {{
                                groupSelect.value = option.value;
                                const groupId = option.getAttribute('data-id');
                                if (groupId) {{
                                    sessionStorage.setItem('groupid', groupId);
                                }}
                                groupSelect.dispatchEvent(new Event('change'));
                                console.log('已選擇可用組別:', option.value, 'GroupID:', groupId);
                                selectedGroup = true;
                                break;
                            }}
                        }}
                    }}
                    
                    // 如果所有組別都已滿，強制啟用一個組別進行測試
                    if (!selectedGroup) {{
                        console.log('所有組別都已滿，強制啟用組別進行測試...');
                        for (let option of groupSelect.options) {{
                            if (option.value === '{self.form_data.group}') {{
                                // 移除 disabled 屬性
                                option.disabled = false;
                                groupSelect.value = '{self.form_data.group}';
                                const groupId = option.getAttribute('data-id');
                                if (groupId) {{
                                    sessionStorage.setItem('groupid', groupId);
                                }}
                                groupSelect.dispatchEvent(new Event('change'));
                                console.log('強制啟用並選擇組別:', '{self.form_data.group}', 'GroupID:', groupId);
                                selectedGroup = true;
                                break;
                            }}
                        }}
                    }}
                    
                    if (!selectedGroup) {{
                        console.error('無法選擇任何組別');
                    }}
                }}
                
                // 等待組別變更事件處理完成
                await new Promise(resolve => setTimeout(resolve, 500));
                
                // 2. 填寫姓名
                const nameInput = document.querySelector('.table_right .name');
                if (nameInput) {{
                    nameInput.value = '{self.form_data.name}';
                    console.log('已填寫姓名:', '{self.form_data.name}');
                }}
                
                // 3. 選擇性別 - 使用正確的選擇器和屬性
                const sexRadio = document.querySelector(`input[name='sextype'][value='{self.form_data.sex}']`);
                if (sexRadio) {{
                    sexRadio.checked = true;
                    // 觸發事件確保狀態更新
                    sexRadio.dispatchEvent(new Event('change'));
                    console.log('已選擇性別:', '{self.form_data.sex}');
                }}
                
                // 4. 填寫出生日期 - 使用正確的選擇器
                const yearSelect = document.querySelector('.table_right .select:nth-child(1)');
                const monthSelect = document.querySelector('.table_right .select:nth-child(2)');  
                const daySelect = document.querySelector('.table_right .select:nth-child(3)');
                
                if (yearSelect) {{
                    yearSelect.value = '{self.form_data.birth_year}';
                    yearSelect.dispatchEvent(new Event('change'));
                    console.log('已選擇出生年:', '{self.form_data.birth_year}');
                }}
                if (monthSelect) {{
                    monthSelect.value = '{self.form_data.birth_month}';
                    monthSelect.dispatchEvent(new Event('change'));
                    console.log('已選擇出生月:', '{self.form_data.birth_month}');
                }}
                if (daySelect) {{
                    daySelect.value = '{self.form_data.birth_day}';
                    daySelect.dispatchEvent(new Event('change'));
                    console.log('已選擇出生日:', '{self.form_data.birth_day}');
                }}
                
                // 5. 選擇證件類型 - 修復：確保選中正確的 radio button
                let certTypeRadio = null;
                if ('{self.form_data.certificate_type}' === '身份證') {{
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
                    certNoInput.value = '{self.form_data.certificate_no}';
                    certNoInput.dispatchEvent(new Event('blur'));
                    console.log('已填寫證件號碼:', '{self.form_data.certificate_no}');
                }}
                
                // 7. 填寫手機號碼
                const mobileInput = document.querySelector('.table_right .mobilenum');
                if (mobileInput) {{
                    mobileInput.value = '{self.form_data.mobile_phone}';
                    console.log('已填寫手機:', '{self.form_data.mobile_phone}');
                }}
                
                // 8. 填寫市話（如果有的話）
                const phoneInput = document.querySelector('.table_right .telNum');
                if (phoneInput && '{self.form_data.phone}') {{
                    phoneInput.value = '{self.form_data.phone}';
                    console.log('已填寫市話:', '{self.form_data.phone}');
                }}
                
                // 9. 填寫地址 - 使用基於 select.js 的邏輯
                const taiwanCities = [
                    '台北市','新北市','桃園市','台中市','台南市','高雄市','基隆市','新竹市',
                    '嘉義市','新竹縣','苗栗縣','彰化縣','南投縣','雲林縣','嘉義縣','屏東縣',
                    '宜蘭縣','花蓮縣','臺東縣','澎湖縣','金門縣','連江縣','國外'
                ];
                
                const cityDistricts = {{
                    0: ['中正區','大同區','中山區','松山區','大安區','萬華區','信義區','士林區','北投區','內湖區','南港區','文山區'],
                    1: ['萬里區','板橋區','新莊區','中和區','永和區','土城區','樹林區','三峽區','鶯歌區','三重區','蘆洲區','五股區','泰山區','林口區','八里區','淡水區','三芝區','石門區','金山區','汐止區','瑞芳區','貢寮區','平溪區','雙溪區','新店區','深坑區','石碇區','坪林區','烏來區'],
                    2: ['桃園區','中壢區','平鎮區','八德區','楊梅區','蘆竹區','大溪區','龍潭區','龜山區','大園區','觀音區','新屋區','復興區']
                }};
                
                const citySelects = document.querySelectorAll('.table_right .address');
                if (citySelects.length >= 2) {{
                    const targetCityIndex = taiwanCities.findIndex(city => city === '{self.form_data.city}');
                    console.log('目標城市索引:', targetCityIndex, '城市:', '{self.form_data.city}');
                    
                    if (targetCityIndex !== -1) {{
                        // 選擇縣市
                        citySelects[0].selectedIndex = targetCityIndex + 1;
                        citySelects[0].value = targetCityIndex.toString();
                        citySelects[0].dispatchEvent(new Event('change'));
                        console.log('已選擇縣市:', '{self.form_data.city}');
                        
                        // 等待區域選單更新
                        await new Promise(resolve => setTimeout(resolve, 1000));
                        
                        // 選擇區域
                        if (cityDistricts[targetCityIndex]) {{
                            const districts = cityDistricts[targetCityIndex];
                            const targetDistrictIndex = districts.findIndex(district => district === '{self.form_data.district}');
                            
                            if (targetDistrictIndex !== -1) {{
                                citySelects[1].selectedIndex = targetDistrictIndex + 1;
                                citySelects[1].value = targetDistrictIndex.toString();
                                citySelects[1].dispatchEvent(new Event('change'));
                                console.log('已選擇區域:', '{self.form_data.district}');
                            }}
                        }}
                    }}
                }}
                
                // 詳細地址
                const addressInput = document.querySelector('.table_right .village');
                if (addressInput) {{
                    addressInput.value = '{self.form_data.address_detail}';
                    console.log('已填寫詳細地址:', '{self.form_data.address_detail}');
                }}
                
                // 10. 填寫Email
                const emailInput = document.querySelector('.table_right .email');
                const email2Input = document.querySelector('.table_right .email2');
                if (emailInput) {{
                    emailInput.value = '{self.form_data.email}';
                    console.log('已填寫Email:', '{self.form_data.email}');
                }}
                if (email2Input) {{
                    email2Input.value = '{self.form_data.email2}';
                    email2Input.dispatchEvent(new Event('blur'));
                    console.log('已填寫確認Email:', '{self.form_data.email2}');
                }}
                
                // 11. 選擇運動種類
                const sportSelect = document.querySelector('.table_right .sport');
                if (sportSelect) {{
                    // 運動種類通常設置為 '其他'
                    sportSelect.value = '其他';
                    console.log('已選擇運動種類: 其他');
                }}
                
                // 12. 選擇資訊管道
                const infoChannelSelect = document.querySelector('.table_right .contionpath');
                if (infoChannelSelect) {{
                    // 資訊管道通常設置為 '其他'
                    for (let option of infoChannelSelect.options) {{
                        if (option.text.includes('其他') || option.value.includes('other')) {{
                            infoChannelSelect.value = option.value;
                            console.log('已選擇資訊管道:', option.text);
                            break;
                        }}
                    }}
                }}
                
                // 13. 填寫緊急聯絡人
                const emergencyNameInput = document.querySelector('.table_right .specialname');
                const emergencyPhoneInput = document.querySelector('.table_right .specialtel');
                const emergencyRelationInput = document.querySelector('.table_right .specialship');
                
                if (emergencyNameInput) {{
                    emergencyNameInput.value = '{self.form_data.emergency_name}';
                    console.log('已填寫緊急聯絡人姓名:', '{self.form_data.emergency_name}');
                }}
                if (emergencyPhoneInput) {{
                    emergencyPhoneInput.value = '{self.form_data.emergency_phone}';
                    console.log('已填寫緊急聯絡人電話:', '{self.form_data.emergency_phone}');
                }}
                if (emergencyRelationInput) {{
                    emergencyRelationInput.value = '{self.form_data.emergency_relationship}';
                    console.log('已填寫關係:', '{self.form_data.emergency_relationship}');
                }}
                
                // 14. 勾選同意條款
                const agreeCheckbox = document.querySelector('.btn_select input[type="checkbox"]');
                if (agreeCheckbox) {{
                    agreeCheckbox.checked = true;
                    console.log('已勾選同意條款');
                }}
                
                console.log('=== 表單填寫完成 ===');
                
                // 等待所有表單事件處理完成
                await new Promise(resolve => setTimeout(resolve, 1000));
                
                return {{ success: true, message: '表單填寫完成' }};
            }})();
            """
            
            # 執行表單填寫腳本
            result = page.evaluate(fill_form_script)
            if result.get('success'):
                print("✅ 表單填寫完成")
            else:
                print(f"⚠️  表單填寫可能存在問題: {result}")
            
        except Exception as e:
            print(f"❌ 填寫表單時發生錯誤: {e}")
            self.validation_errors.append(f"表單填寫錯誤: {e}")
    
    def _debug_verification_logic(self, page) -> Dict[str, Any]:
        """調試驗證邏輯 - 模擬 register.js 中的 Verification 函數"""
        
        debug_script = """
        (function() {
            console.log('🔍 開始調試驗證邏輯...');
            
            // 收集表單數據 (模擬 bindtap 函數中的數據收集邏輯)
            const formData = {};
            const debugInfo = {
                parame: [],
                daytime: [],
                Communication: [],
                agrement: false,
                validationErrors: [],
                Whether: false
            };
            
            try {
                // 1. 獲取組別值 - 加強處理
                let classtype = $('.table_right .group').eq(0).val();
                
                // 如果組別為空或null，嘗試獲取選中的option文本
                if (!classtype || classtype === '' || classtype === null) {
                    const selectedOption = $('.table_right .group option:selected');
                    if (selectedOption.length > 0 && selectedOption.val() !== '') {
                        classtype = selectedOption.val();
                        console.log('從選中option獲取組別:', classtype);
                    } else {
                        // 如果仍然沒有值，檢查是否有可用的組別
                        const availableOptions = $('.table_right .group option:not(:disabled)').not('[value=""]');
                        if (availableOptions.length > 0) {
                            classtype = availableOptions.first().val();
                            // 嘗試設置這個值
                            $('.table_right .group').val(classtype);
                            console.log('設置第一個可用組別:', classtype);
                        } else {
                            console.warn('所有組別都已滿，將使用null值進行測試');
                            classtype = null;
                        }
                    }
                }
                
                formData.classtype = classtype;
                console.log('最終組別值:', classtype);
                
                // 2. 獲取姓名
                const name = $('.table_right .name').val();
                formData.name = name;
                console.log('姓名:', name);
                
                // 3. 獲取性別
                const sexRadio = $("input[name='sextype']:checked");
                const sextype = sexRadio.attr('sextype');
                const sex = sexRadio.val();
                formData.sextype = sextype;
                formData.sex = sex;
                console.log('性別:', sex, '性別類型:', sextype);
                
                // 4. 獲取出生日期
                const birthyear = $('.table_right .select').eq(0).val();
                const birthmonth = $('.table_right .select').eq(1).val();
                const birthday = $('.table_right .select').eq(2).val();
                formData.birthyear = birthyear;
                formData.birthmonth = birthmonth;
                formData.birthday = birthday;
                console.log('出生日期:', birthyear, birthmonth, birthday);
                
                // 5. 獲取證件類型
                const papertypeRadio = $("input[name='papertype']:checked");
                const papertype = papertypeRadio.attr('papertype');
                const papers = papertypeRadio.val();
                formData.papertype = papertype;
                formData.papers = papers;
                console.log('證件類型:', papers, '證件類型屬性:', papertype);
                
                // 6. 獲取證件號碼
                const papernumber = $('.table_right .numbers').val();
                formData.papernumber = papernumber;
                console.log('證件號碼:', papernumber);
                
                // 7. 獲取聯絡電話
                const mobileNum = $('.table_right .mobilenum').val();
                const telNum = $('.table_right .telNum').val();
                formData.mobileNum = mobileNum;
                formData.telNum = telNum;
                console.log('手機:', mobileNum, '市話:', telNum);
                
                // 8. 獲取通訊地址
                const urban = $('.table_right .address').eq(0).children('option:selected').text();
                const town = $('.table_right .address').eq(1).children('option:selected').text();
                const village = $('.table_right .village').val();
                formData.urban = urban;
                formData.town = town;
                formData.village = village;
                console.log('地址:', urban, town, village);
                
                // 9. 獲取電子郵箱
                const email = $('.table_right .email').val();
                const email2 = $('.table_right .email2').val();
                formData.email = email;
                formData.email2 = email2;
                console.log('郵箱:', email, '確認郵箱:', email2);
                
                // 10. 獲取運動種類和信息渠道
                const sporttype = '其他';
                const contionpath = $('.table_right .contionpath').eq(0).val() || '其他';
                formData.sporttype = sporttype;
                formData.contionpath = contionpath;
                console.log('運動種類:', sporttype, '信息渠道:', contionpath);
                
                // 11. 獲取緊急聯絡人
                const specialname = $('.table_right .specialname').val();
                const specialtel = $('.table_right .specialtel').val();
                const specialship = $('.table_right .specialship').val();
                formData.specialname = specialname;
                formData.specialtel = specialtel;
                formData.specialship = specialship;
                console.log('緊急聯絡人:', specialname, specialtel, specialship);
                
                // 12. 獲取是否同意書
                const agrement = $('.btn_select input').is(':checked');
                formData.agrement = agrement;
                console.log('同意條款:', agrement);
                
                // 構建驗證參數 (模擬 register.js 中的參數結構)
                const parame = [
                    classtype,    // 0
                    name,         // 1  
                    sex,          // 2
                    papers,       // 3
                    papernumber,  // 4
                    mobileNum,    // 5
                    email,        // 6
                    email2,       // 7
                    sporttype,    // 8
                    contionpath,  // 9
                    specialname,  // 10
                    specialtel,   // 11
                    specialship,  // 12
                ];
                
                const daytime = [birthyear, birthmonth, birthday];
                const Communication = [urban, town, village];
                
                debugInfo.parame = parame;
                debugInfo.daytime = daytime;
                debugInfo.Communication = Communication;
                debugInfo.agrement = agrement;
                
                console.log('🔍 驗證參數:');
                console.log('- parame:', parame);
                console.log('- daytime:', daytime);
                console.log('- Communication:', Communication);
                console.log('- agrement:', agrement);
                
                // 模擬 Verification 函數的驗證邏輯
                let Whether = false;
                
                console.log('🔍 開始參數驗證...');
                
                // 特別處理組別已滿的情況
                if (parame[0] == null || parame[0] == '' || parame[0] == undefined) {
                    console.warn('⚠️  檢測到組別為null，檢查是否所有組別都已滿...');
                    const allOptions = $('.table_right .group option');
                    const availableOptions = $('.table_right .group option:not(:disabled)').not('[value=""]');
                    console.log(`總組別數: ${allOptions.length}, 可用組別數: ${availableOptions.length}`);
                    
                    if (availableOptions.length === 0) {
                        console.warn('🚫 所有組別都已滿，這是導致組別為null的原因');
                        debugInfo.validationErrors.push('所有組別都已滿，無法選擇組別');
                    }
                }
                
                // 檢查參數數組
                for (let i = 0; i < parame.length; i++) {
                    if (parame[i] == '' || parame[i] == null || parame[i] == undefined) {
                        const fieldNames = ['組別', '姓名', '性別', '證件類型', '證件號碼', '手機', '郵箱', '確認郵箱', '運動種類', '信息渠道', '緊急聯絡人姓名', '緊急聯絡人電話', '關係'];
                        console.error(`❌ 參數驗證失敗 - 索引 ${i} (${fieldNames[i]}) 的值:`, parame[i]);
                        debugInfo.validationErrors.push(`參數驗證失敗: ${fieldNames[i]} 值為 ${parame[i]}`);
                        Whether = true;
                    }
                }
                
                // 檢查出生日期
                for (let j = 0; j < daytime.length; j++) {
                    if (daytime[j] == '0') {
                        const timeFields = ['出生年', '出生月', '出生日'];
                        console.error(`❌ 出生日期驗證失敗 - 索引 ${j} (${timeFields[j]}) 的值:`, daytime[j]);
                        debugInfo.validationErrors.push(`出生日期驗證失敗: ${timeFields[j]} 值為 ${daytime[j]}`);
                        Whether = true;
                    }
                }
                
                // 檢查地址信息
                for (let z = 0; z < Communication.length; z++) {
                    if (Communication[z] == '0' || Communication[z] == '' || Communication[z] == null || Communication[z] == undefined) {
                        const addressFields = ['縣市', '鄉鎮市區', '詳細地址'];
                        console.error(`❌ 地址驗證失敗 - 索引 ${z} (${addressFields[z]}) 的值:`, Communication[z]);
                        debugInfo.validationErrors.push(`地址驗證失敗: ${addressFields[z]} 值為 ${Communication[z]}`);
                        Whether = true;
                    }
                }
                
                // 檢查同意條款
                if (agrement == false) {
                    console.error('❌ 同意條款驗證失敗 - agrement 的值:', agrement);
                    debugInfo.validationErrors.push(`同意條款驗證失敗: agrement 值為 ${agrement}`);
                    Whether = true;
                }
                
                debugInfo.Whether = Whether;
                
                console.log('🔍 驗證結果 Whether:', Whether);
                
                if (Whether == true) {
                    console.error('🚫 表單驗證失敗');
                    console.error('失敗原因:', debugInfo.validationErrors);
                } else {
                    console.log('✅ 表單驗證成功');
                }
                
                return {
                    success: true,
                    formData: formData,
                    debugInfo: debugInfo,
                    Whether: Whether,
                    validationPassed: !Whether
                };
                
            } catch (error) {
                console.error('調試過程中發生錯誤:', error);
                return {
                    success: false,
                    error: error.message,
                    formData: formData,
                    debugInfo: debugInfo
                };
            }
        })();
        """
        
        try:
            result = page.evaluate(debug_script)
            print(f"🔍 驗證調試結果: {result}")
            return result
        except Exception as e:
            print(f"❌ 執行調試腳本時發生錯誤: {e}")
            return {"success": False, "error": str(e)}
    
    def _attempt_submit(self, page) -> Dict[str, Any]:
        """嘗試提交表單"""
        try:
            # 點擊下一步按鈕
            submit_button = page.locator('.footer_button button')
            if submit_button.is_visible():
                print("🖱️  點擊下一步按鈕...")
                
                # 監聽可能的 alert
                alerts = []
                page.on("dialog", lambda dialog: alerts.append({
                    "type": dialog.type,
                    "message": dialog.message
                }) and dialog.accept())
                
                # 點擊提交
                submit_button.click()
                
                # 等待可能的響應
                page.wait_for_timeout(3000)
                
                # 檢查是否有頁面跳轉
                current_url = page.url
                print(f"當前 URL: {current_url}")
                
                if "check_data.html" in current_url:
                    print("✅ 成功跳轉到確認頁面")
                    return {
                        "success": True,
                        "message": "表單提交成功，已跳轉到確認頁面",
                        "url": current_url,
                        "alerts": alerts
                    }
                else:
                    print("⚠️  未跳轉到確認頁面")
                    return {
                        "success": False,
                        "message": "表單提交可能失敗，未跳轉到確認頁面",
                        "url": current_url,
                        "alerts": alerts
                    }
            
        except Exception as e:
            print(f"❌ 提交表單時發生錯誤: {e}")
            return {
                "success": False,
                "error": str(e)
            }


def main():
    """主函數"""
    print("🚀 開始調試台灣路跑網表單驗證...")
    
    # 創建測試數據
    form_data = FormData(
        group="C組",
        name="王志明",
        sex="男/Male",
        birth_year="1994",
        birth_month="5",
        birth_day="15",
        certificate_type="身份證",
        certificate_no="A109728019",  # 使用有效的台湾身份证格式
        mobile_phone="0912345678",
        email="test@example.com",
        email2="test@example.com",
        city="新北市",
        district="板橋區",
        address_detail="中山路一段88號",
        emergency_name="緊急聯絡人",
        emergency_phone="0987654321",
        emergency_relationship="配偶",
        agree_terms=True
    )
    
    # 創建調試器
    debugger = FormValidationDebugger(form_data)
    
    # 執行調試
    with sync_playwright() as playwright:
        result = debugger.run_debug(playwright)
    
    # 輸出結果
    print("\n" + "="*60)
    print("🔍 調試結果摘要")
    print("="*60)
    
    if "error" in result:
        print(f"❌ 調試過程發生錯誤: {result['error']}")
    else:
        debug_info = result.get("debug_result", {}).get("debugInfo", {})
        whether = debug_info.get("Whether", "未知")
        validation_errors = debug_info.get("validationErrors", [])
        
        print(f"Whether 結果: {whether}")
        print(f"驗證是否通過: {'❌ 失敗' if whether else '✅ 通過'}")
        
        if validation_errors:
            print("\n驗證錯誤詳情:")
            for i, error in enumerate(validation_errors, 1):
                print(f"  {i}. {error}")
        
        submit_result = result.get("submit_result", {})
        if submit_result:
            if submit_result.get("success"):
                print(f"\n表單提交: ✅ {submit_result.get('message', '成功')}")
            else:
                print(f"\n表單提交: ❌ {submit_result.get('message', '失敗')}")
                if submit_result.get("alerts"):
                    print("Alert 消息:")
                    for alert in submit_result["alerts"]:
                        print(f"  - {alert['type']}: {alert['message']}")
    
    # 保存完整結果到 JSON 文件
    with open('/Users/paulchang/repository/fast5k-proj/debug_result.json', 'w', encoding='utf-8') as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    
    print(f"\n完整調試結果已保存到: debug_result.json")


if __name__ == "__main__":
    main()
