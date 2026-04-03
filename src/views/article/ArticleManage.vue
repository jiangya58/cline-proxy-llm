<script setup>
import { ref } from 'vue'
import { Edit, Delete } from '@element-plus/icons-vue'
import ChannelSelect from './components/ChannelSelect.vue'
import {artGetListService} from '@/api/article'
import {formatTime} from '@/utils/format'

const articleList = ref([])
const params = ref({
  pagenum:1,
  pagesize:5,
  cate_id:'',
  state:''
})
const loading = ref(false)
const totalCount = ref(0)
const visableDrawer = ref(false)

const getAticleList = async () => {
  loading.value = true
const res = await artGetListService(params.value)
articleList.value = res.data.data
totalCount.value = res.data.total
loading.value = false
console.log(res.data)
}
getAticleList()

const onSizeChange = (size) => {
  // console.log('页面大小变化',size)
  params.value.pagesize = size
  params.value.pagenum = 1
  getAticleList()
}
const onCurrentChange = (page) => {
  // console.log('页面变化',page)
  params.value.pagenum = page
  getAticleList()
}

const onAddArticle = () => {
  visableDrawer.value = true
}
const onEditArticle = (row) => {
  console.log(row)
}
const onDelArticle = (row) => {
  console.log(row)
}

const onSearch = () => {
  params.value.pagenum = 1
  getAticleList()
}

const onReset = () => {
  params.value.pagenum = 1
  params.value.cate_id = ''
  params.value.state = ''
  getAticleList()
}

</script>
<template>
  <!--componet中的组件无需注册，直接使用-->
  <page-container title="文章管理">
    <template #extra>
      <el-button @click="onAddArticle">添加文章</el-button>
    </template>
    <el-form inline>
      <el-form-item label="文章分类:">
        <!-- Vue2 => v-model :value 和 @input 的简写 -->
        <!-- Vue3 => v-model :modelValue 和 @update:modelValue 的简写 -->
        <channel-select v-model="params.cate_id"></channel-select>
        <!-- Vue3 => v-model:cid   :cid 和 @update:cid 的简写 -->
        <!-- <channel-select v-model:cid="params.cate_id"></channel-select> -->
      </el-form-item>
      <el-form-item label="文章状态:">
        <el-select
          v-model="params.state"
          style="width: 200px">
          <el-option label="已发布" value="已发布"></el-option>
          <el-option label="草稿" value="草稿"></el-option>
        </el-select>
      </el-form-item>
      <el-form-item>
        <el-button type="primary" @click="onSearch">搜索</el-button>
      </el-form-item>
      <el-form-item>
        <el-button @click="onReset">重置</el-button>
      </el-form-item>
      <el-table v-loading="loading" :data="articleList" >
        <el-table-column label="文章标题" prop="title">
          <template #default="{ row }">
            <el-link type="primary" underline="never">{{ row.title }}</el-link>
          </template>
        </el-table-column>
        <el-table-column label="分类" prop="cate_name"></el-table-column>
        <el-table-column label="发表时间" prop="pub_date">
          <template #default="{row}">
            {{ formatTime(row.pub_date) }}
          </template>
        </el-table-column>
        <el-table-column label="状态" prop="state"></el-table-column>
        <el-table-column label="操作" width="100">
          <!-- row 就是 channelList 的一项，$index 下标 -->
          <template #default="{ row, $index }">
            <el-button
              :icon="Edit"
              circle
              plain
              type="primary"
              @click="onEditArticle(row, $index)"
            ></el-button>
            <el-button
              :icon="Delete"
              circle
              plain
              type="danger"
              @click="onDelArticle(row, $index)"
            ></el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="params.pagenum"
        v-model:page-size="params.pagesize"
        :page-sizes="[2, 3, 5,10]"
        :background="true"
        layout="total, sizes, prev, pager, next, jumper"
        :total="totalCount"
        @size-change="onSizeChange"
        @current-change="onCurrentChange"
        style="margin: 20px;justify-content: flex-end;"
      />
      <el-drawer
        v-model="visableDrawer"
        title="I am the title"
        size="50%"
        :direction="rtl"
        :before-close="handleClose"
      >
        <span>Hi, there!</span>
      </el-drawer>
    </el-form>
  </page-container>
</template>

<style lang="scss" scoped></style>
