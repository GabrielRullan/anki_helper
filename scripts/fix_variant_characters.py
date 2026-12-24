import os
import sys
import json
import urllib.request
import re

sys.stdout.reconfigure(encoding='utf-8')

ANKICONNECT_URL = 'http://127.0.0.1:8765'

def request_anki(action, **params):
    payload = {"action": action, "version": 6}
    if params:
        payload["params"] = params
    req = urllib.request.Request(
        ANKICONNECT_URL,
        data=json.dumps(payload).encode('utf-8'),
        headers={'Content-Type': 'application/json'}
    )
    with urllib.request.urlopen(req, timeout=25) as response:
        res = json.loads(response.read().decode('utf-8'))
        if res.get('error'):
            raise RuntimeError(f"AnkiConnect error on {action}: {res['error']}")
        return res.get('result')

# 1. Dictionary of replacements for traverse_words_db.json
TRAVERSE_REPLACEMENTS = {
    '赞同': 'to approve; to agree with; to endorse',
    '叠': 'to fold; to pile up; to repeat; layer',
    '纹身': 'tattoo; to get a tattoo',
    '奇迹': 'miracle; miraculous; wonder; marvel',
    '动荡': 'unrest; upheaval; turbulent; turmoil',
    '荡漾': 'to ripple; to undulate; to billow',
    '一个劲儿': 'continuously; persistently; stubbornly; without stopping',
    '魂': 'soul; spirit',
    '老伴儿': 'spouse (of an elderly couple); husband or wife',
    '贪玩儿': 'playful; fond of playing; naughty',
    '俊': 'handsome; smart; talented',
    '夸夸其谈': 'to boast; to talk big; bombastic talk',
    '粘': 'sticky; glutinous; (also zhān: to stick; to paste)',
    '磷': 'phosphorus',
    '飘': 'to float in the air; to flutter; to drift',
    '泄': 'to leak; to divulge; to vent; to discharge',
    '傻逼': '(slang, vulgar) idiot; fool',
    '劫': 'to rob; to plunder; catastrophe; kalpa',
    '没准儿': 'perhaps; maybe; unpredictable; not sure',
    '邪': 'evil; wicked; demonic; abnormal',
    '下功夫': 'to put in time and effort; to work hard',
    '凶狠': 'fierce; ferocious; malicious',
    '艰巨': 'arduous; formidable; extremely difficult',
    '柜台': 'counter; bar; front desk',
    '亩': 'mu (Chinese unit of land area, ~667 m² / 1/6 acre)',
    '纯朴': 'simple and unsophisticated; honest; pure',
    '雇': 'to hire; to employ; to rent',
    '雇主': 'employer',
    '溢': 'to overflow; to spill over; excessive',
    '沉淀': 'to settle; precipitate; sediment',
    '葬': 'to bury; to inter',
    '砖': 'brick; tile',
    '帆': 'sail; canvas',
    '秤': 'steelyard balance; scale; to weigh (chèng / chēng)',
    '纳闷儿': 'to feel puzzled; to wonder; perplexed',
    '玩意儿': 'thing; gadget; toy; plaything; trick',
    '驮': 'to carry on the back (of a pack animal); load',
    '闸': 'sluice gate; floodgate; brake; electrical switch',
    '火暴': 'explosive; fiery; booming; vigorous',
    '绣': 'to embroider; embroidery',
    '钩': 'hook; to hook; check mark',
    '大腕儿': 'big shot; top star; VIP',
    '绷': 'to stretch tight; taut; to bind; bandage',
    '拽': 'to drag; to pull; to haul (also zhuài: to fling; to throw)',
    '做证': 'to testify; to bear witness; to give evidence',
    '知识分子': 'intellectual; educated person',
    '秘诀': 'secret of success; magic formula; secret trick',
    '锈': 'rust; to rust; corrode',
    '锯': 'saw; to saw; to cut with a saw',
    '局限': 'to limit; to confine; restriction',
    '打盹儿': 'to doze off; to take a catnap; to nod off',
    '竖': 'vertical; upright; to erect; vertical stroke in Chinese characters',
    '得意扬扬': 'triumphantly; elated; immensely proud',
    '鹅': 'goose'
}

def update_anki_character_notes():
    print("\n--- 1. Updating Anki Character Notes in Chinese::Char ---")
    
    updates = [
        {
            'note_id': 1778227239834,
            'hanzi': '酬',
            'fields': {
                'English': 'Reward'
            },
            'reason': 'Fix "Old variant of 酬[chou2]" -> "Reward"'
        },
        {
            'note_id': 1778227240351,
            'hanzi': '昆',
            'fields': {
                'English': 'Elder Brother',
                'Translation of Words': 'Cancún, Kunqu opera'
            },
            'reason': 'Fix "Variant Of 崑|昆[kun1]" -> "Elder Brother" and dictionary lookup artifact'
        },
        {
            'note_id': 1778227240656,
            'hanzi': '砖',
            'fields': {
                'English': 'Brick',
                'Scene': 'In Front [1] of the -an set, Daddy Pig 猪 (zhū) watches James Bond 007 karate-chop a heavy Stone into a solid BRICK.'
            },
            'reason': 'Fix "Variant Of 甎|砖[zhuan1]" -> "Brick" and clean scene'
        },
        {
            'note_id': 1778227239512,
            'hanzi': '眉',
            'fields': {
                'Translation of Words': 'Moth eyebrows, To beam with joy'
            },
            'reason': 'Fix "Variant of 蛾眉[e2 mei2]" -> "Moth eyebrows"'
        },
        {
            'note_id': 1778227240333,
            'hanzi': '狡',
            'fields': {
                'Translation of Words': 'Devious, Cunning / Crafty'
            },
            'reason': 'Fix "Variant of 狡猾[jiao3 hua2]" -> "Cunning / Crafty"'
        },
        {
            'note_id': 1778227240383,
            'hanzi': '懵',
            'fields': {
                'Translation of Words': 'Dazed / Flustered, Confused'
            },
            'reason': 'Fix "Variant of 蒙圈[meng1 quan1]" -> "Dazed / Flustered"'
        }
    ]

    # Backup notes first
    nids = [u['note_id'] for u in updates]
    curr_info = request_anki('notesInfo', notes=nids)
    backup_file = 'data/char_variants_anki_backup.json'
    with open(backup_file, 'w', encoding='utf-8') as f:
        json.dump(curr_info, f, ensure_ascii=False, indent=2)
    print(f"Backed up {len(curr_info)} Anki notes to {backup_file}")

    for u in updates:
        nid = u['note_id']
        hanzi = u['hanzi']
        flds = u['fields']
        try:
            request_anki('updateNoteFields', note={'id': nid, 'fields': flds})
            print(f"  ✓ Updated [{hanzi}] (NID {nid}): {flds}")
        except Exception as e:
            print(f"  ✗ Failed to update [{hanzi}] (NID {nid}): {e}")

def update_traverse_words_db():
    print("\n--- 2. Updating data/traverse_words_db.json ---")
    filepath = 'data/traverse_words_db.json'
    with open(filepath, 'r', encoding='utf-8') as f:
        words = json.load(f)

    updated_count = 0
    for item in words:
        w = item.get('word', '')
        m = item.get('meaning', '')
        if 'variant of' in m.lower():
            if w in TRAVERSE_REPLACEMENTS:
                new_meaning = TRAVERSE_REPLACEMENTS[w]
                item['meaning'] = new_meaning
                updated_count += 1
                print(f"  ✓ [{w}] ({item.get('pinyin')}): '{m}' -> '{new_meaning}'")
            else:
                print(f"  ⚠ Warning: [{w}] has variant of but not in replacements map!")

    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(words, f, ensure_ascii=False, indent=2)
    print(f"Updated {updated_count} entries in {filepath}")

def update_scene_and_queue_files():
    print("\n--- 3. Updating Scene and Queue Data Files ---")
    files_to_check = [
        'data/active_scenes_merged.json',
        'data/active_needs_scene_update.json',
        'data/active_scenes_input_2.json',
        'data/active_scenes_output_2.json',
        'data/remaining_images_queue.json',
        'data/all_missing_scenes_merged.json',
        'data/missing_scenes_input_1.json',
        'data/missing_scenes_output_1.json',
        'data/missing_scenes_input_2.json',
        'data/missing_scenes_output_2.json',
        'data/missing_scenes_input_3.json',
        'data/missing_scenes_output_3.json'
    ]

    for filepath in files_to_check:
        if not os.path.exists(filepath):
            continue
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()

        new_content = content
        # Replacements
        replacements = [
            ('Variant Of 甎|砖[zhuan1]', 'Brick'),
            ('variant of 甎|砖[zhuan1]', 'Brick'),
            ('variant of 莊|庄[zhuang1]', 'Villa'),
            ('variant of 隸|隶[li4]', 'Servant'),
            ('variant of 兔[tu4]', 'Rabbit'),
            ('variant of 兎[tu4]', 'Rabbit'),
            ('variant of 悠[you1]', 'Distant / Swift'),
            ('(VARIANT OF 甎|砖[ZHUAN1])', '')
        ]

        file_changed = False
        for old_s, new_s in replacements:
            if old_s in new_content:
                new_content = new_content.replace(old_s, new_s)
                file_changed = True

        # Clean any double spaces caused by scene replacement: e.g. "BRICK  ." -> "BRICK."
        new_content = new_content.replace('BRICK .', 'BRICK.')
        new_content = new_content.replace('BRICK  ', 'BRICK ')

        if file_changed:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f"  ✓ Cleaned variants in {filepath}")

def main():
    update_anki_character_notes()
    update_traverse_words_db()
    update_scene_and_queue_files()
    print("\nAll data file and Anki card fixes completed!")

if __name__ == '__main__':
    main()
