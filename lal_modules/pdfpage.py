from pypdf import PdfReader, PdfWriter

class PDFPagePick:
    """
    class PDFPagePick
    Select any page you want and then organize them into a new PDF file
    """
    def __init__(self, src, output_filename):
        self.__src_path = src
        self.__src = PdfReader(src)
        self.__output = PdfWriter()
        self.__output_filename = output_filename

    def pick_individual_pages(self, page_num_list):
        for page_num in page_num_list:
            if self.__is_valid_page_num(self.__src, page_num):
                # Read the template afresh for each pick. pypdf's PdfWriter
                # caches clones by source-object identity, so adding the SAME
                # page object twice would alias both output pages onto one
                # object; a new reader yields a distinct object each time.
                reader = PdfReader(self.__src_path)
                self.__output.add_page(reader.pages[page_num])
            else:
                print(f'pageNum {page_num} does not exist. Pass')

    def insert_blank_page(self):
        self.__output.add_blank_page()

    def save(self):
        with open(self.__output_filename, 'wb') as output_stream:
            self.__output.write(output_stream)

    def __is_valid_page_num(self, target, page_num):
        if page_num < 0 or page_num > len(target.pages) - 1:
            print('Invalid pageNum')
            return False
        return True

class PDFPageMerge:
    """
    class PDFPageMerge
    It merges 2 pdf files into a new one.
    """
    def __init__(self, src, dest, output_filename):
        self.__src = PdfReader(src)
        self.__dest = PdfReader(dest)
        self.__output_filename = output_filename
        self.__output = PdfWriter()

    def merge_src_page_to_dest_page(self, src_page_num, dest_page_num):
        if (self.__is_valid_page_num(self.__src, src_page_num)
                and self.__is_valid_page_num(self.__dest, dest_page_num)):
            # Attach the destination page to the writer first, then stamp the
            # source page onto it. Merging a reader page that is not attached
            # to a writer is deprecated in pypdf and documented as unreliable.
            dest_page = self.__output.add_page(self.__dest.pages[dest_page_num])
            dest_page.merge_page(self.__src.pages[src_page_num])

    def get_src_total_page(self):
        return len(self.__src.pages)

    def save(self):
        with open(self.__output_filename, 'wb') as output_stream:
            self.__output.write(output_stream)

    def __is_valid_page_num(self, target, page_num):
        if page_num < 0 or page_num > len(target.pages) - 1:
            print('Invalid pageNum')
            return False
        return True
