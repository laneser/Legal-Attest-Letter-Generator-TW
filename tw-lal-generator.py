#!/usr/local/bin/python3
# /// script
# requires-python = ">=3.14"
# dependencies = [
#     "reportlab>=4",
#     "pypdf>=4",
# ]
# ///
import argparse
from lal_modules import core, jsoninput

def main():
    args = process_args()

    if args.json:
        params = jsoninput.load_from_json(args.json)
    else:
        params = _load_from_args(args)
    if params is None:
        return

    core.generate_text_and_letter(params['senders'], params['senders_addr'],
                                  params['receivers'], params['receivers_addr'],
                                  params['ccs'], params['cc_addr'],
                                  params['text'])
    core.merge_text_and_letter(params['output'])
    core.clean_temp_files()

    print('Done. Filename: ', params['output'])

def _load_from_args(args):
    if not args.article_file:
        print('請提供存證信函全文之純文字檔路徑，或改用 --json。')
        return None
    text = core.read_main_article(args.article_file)
    if not text:
        return None
    return {
        'senders': args.senderName,
        'senders_addr': args.senderAddr,
        'receivers': args.receiverName,
        'receivers_addr': args.receiverAddr,
        'ccs': args.ccName,
        'cc_addr': args.ccAddr,
        'text': text,
        'output': args.outputFileName,
    }

def process_args():
    arg_parser = argparse.ArgumentParser(
                            description='台灣郵局存證信函產生器 ' + core.VERSION,
                            add_help=False)
    arg_parser.add_argument('--help',
                            action='help',
                            help='顯示使用說明')
    arg_parser.add_argument('article_file',
                            nargs='?',
                            action='store',
                            help='存證信函全文之純文字檔路徑（未使用 --json 時必填）')
    arg_parser.add_argument('--json',
                            action='store',
                            metavar='JSON 檔案路徑',
                            help='以單一 JSON 檔描述所有欄位（姓名、地址、內文、輸出檔名），'
                                 '提供時將忽略其他姓名／地址／內文參數')
    arg_parser.add_argument('--senderName',
                            action='append',
                            nargs='+',
                            metavar='寄件人姓名',
                            default=[])
    arg_parser.add_argument('--senderAddr',
                            action='append',
                            metavar='寄件人詳細地址',
                            default=[])
    arg_parser.add_argument('--receiverName',
                            action='append',
                            nargs='+',
                            metavar='收件人姓名',
                            default=[])
    arg_parser.add_argument('--receiverAddr',
                            action='append',
                            metavar='收件人詳細地址',
                            default=[])
    arg_parser.add_argument('--ccName',
                            action='append',
                            nargs='+',
                            metavar='副本收件人姓名',
                            default=[])
    arg_parser.add_argument('--ccAddr',
                            action='append',
                            metavar='副本收件人詳細地址',
                            default=[])
    arg_parser.add_argument('--outputFileName',
                            action='store',
                            metavar='輸出之檔案名稱',
                            default='output.pdf')
    return arg_parser.parse_args()

##############################
### Main program goes here
##############################
if __name__ == '__main__':
    main()
